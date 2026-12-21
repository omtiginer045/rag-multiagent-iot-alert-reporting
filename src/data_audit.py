"""
Aşama 03 - Veri denetimi (data audit) — chunk'lı sürüm (≈45M satır, 16 GB RAM)

Kullanım (ayarlar configs/protocol.yaml'dan okunur):
    # 1) 100 bin satırlık kesit (hızlı deneme; SHA-256 yine tam dosya için hesaplanır)
    python src/data_audit.py --nrows 100000 --mapping configs/label_mapping_DRAFT.csv --out results/audit_sample100k
    # 2) Yalnız ham etiket envanteri (mapping gerekmez)
    python src/data_audit.py --inventory-only
    # 3) Tam denetim
    python src/data_audit.py --mapping configs/label_mapping_DRAFT.csv

Ne yapar (protokol Bölüm 03):
  1. Dosya manifesti: SHA-256, boyut, satır/sütun sayısı, sütunlar, config hash, git commit.
  2. Ham etiket envanteri (8 sınıfa eşlemeden ÖNCE); ham yazım ve normalize (strip + BÜYÜK HARF)
     karşılığı birlikte. Aynı etiketin farklı yazımları raporlanır.
  3. Etiketleri label_mapping ile BÜYÜK/KÜÇÜK HARF DUYARSIZ eşler. Eşlenemeyen etiket görülürse
     ilk görüldüğü chunk'ta DURUR (hiçbir aile sessizce dışlanmaz). Mapping'de olup veride
     görülmeyen etiketler (ör. "unverified" olanlar) raporlanır.
  4. Sütun rolleri: label, yaml'daki excluded_cols (ör. binary_label), ad kalıbıyla şüpheli
     (excluded_leaky), split metadatası (split_metadata), sayısal olmayan (non_numeric_review), feature.
  5. Kalite: NaN, +/-Inf, sayıya çevrilemeyen değer, negatif değer, sabit sütun, min/max,
     ortalama/std (akışlı), benzersiz değer sayısı (1000'e kadar tam, üstü ">1000").
  6. Feature-only hash: etiket ve dışlanan sütunlar hariç, sabit kolon sırası, float64,
     Inf->NaN (tek eksik değer temsili), -0.0->0.0. İki bağımsız 64-bit hash (128-bit anahtar):
     birinci hash'i aynı, ikincisi farklı satırlar "hash çakışması" olarak sayılır; duplicate
     grupları iki hash birlikte eşitse oluşur.
  7. Duplicate ve çelişki: aynı feature vektörü farklı ana sınıf taşıyorsa çelişkili grup
     (otomatik çoğunluk etiketi VERİLMEZ, hiçbir satır silinmez).
  8. Zorunlu veri tablosu (Ham N / Geçerli N / Duplicate N / Çelişki N) + alt tür tablosu + rapor.

Bellek: CSV --chunksize satırlık parçalarla okunur. Satır başına yalnız iki hash (uint64),
sınıf kodu (int8), alt tür kodu (int16) ve geçerlilik bayrağı tutulur (≈20 byte/satır;
45M satır ≈ 0,9 GB). Hash'ler float64 üzerinden hesaplanır: float32'ye indirmek farklı
değerleri aynı vektör gibi gösterip sahte duplicate üretebilir.

Satır-grup dosyası (split aşamasında kullanılır) büyük olduğu için Git dışında tutulur:
    data/interim/<out klasör adı>/row_feature_hash.parquet

Bu betik veriyi DEĞİŞTİRMEZ ve SİLMEZ; yalnız rapor üretir. Rastgelelik içermez (seed gerekmez).
Dışlama/karantina kararları danışman onayıyla sonraki adımda verilir.
"""
import argparse
import hashlib
import importlib.util
import json
import os
import re
import subprocess
import sys
import time
from datetime import datetime, timezone

import numpy as np
import pandas as pd
import yaml

HASH_KEY_1 = "0123456789123456"   # pandas varsayılan anahtarı
HASH_KEY_2 = "audit-hash-key-2"   # ikinci bağımsız hash (16 karakter)
UNIQUE_CAP = 1000                 # sütun başına tam izlenen benzersiz değer üst sınırı

# Ad kalıbıyla hedefi ifşa edebilecek sütunlar (yaml excluded_cols'a EK olarak)
LEAKY_PATTERNS = re.compile(
    r"(label|class|attack|target|^id$|_id$|row.?index|^index$|unnamed|^file|filename|^source)",
    re.IGNORECASE)
# Split metadatası: tam ad eşleşmesi (ör. "Time_To_Live" bir feature'dır, zaman damgası değildir)
META_PATTERNS = re.compile(
    r"^(ts|time|timestamp|date|datetime|stime|ltime|device.*|mac.*|src.?ip|dst.?ip|ip|"
    r"src.?port|dst.?port|session.*|flow.?id|pcap.*|capture.*)$",
    re.IGNORECASE)


# ----------------------------------------------------------------------------- yardımcılar
def sha256_file(path, block=1 << 20):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(block), b""):
            h.update(chunk)
    return h.hexdigest()


def git_commit():
    try:
        return subprocess.check_output(["git", "rev-parse", "HEAD"], text=True,
                                       stderr=subprocess.DEVNULL).strip()
    except Exception:
        return None


def norm_label(s):
    """Etiket normalizasyonu: baş/son boşluk silinir, BÜYÜK HARF'e çevrilir; boş -> NA."""
    s = s.astype("string").str.strip().str.upper()
    return s.mask(s == "")


def load_mapping(path, classes):
    m = pd.read_csv(path, dtype=str).fillna("")
    need = {"raw_label", "main_class"}
    if not need.issubset(m.columns):
        sys.exit(f"[HATA] {path} şu sütunları içermeli: {need}")
    bad = set(m["main_class"]) - set(classes)
    if bad:
        sys.exit(f"[HATA] Mapping'de tanımsız ana sınıf: {bad}. İzinli: {classes}")
    m["key"] = m["raw_label"].str.strip().str.upper()
    dup = m["key"][m["key"].duplicated()]
    if len(dup):
        sys.exit(f"[HATA] Mapping'de (büyük/küçük harf duyarsız) tekrar eden etiket: {list(dup)}")
    return m


class RunningStats:
    """Sütun bazlı akışlı istatistik (chunk'lar arası birleştirme: Chan et al.)."""

    def __init__(self, cols):
        k = len(cols)
        self.cols = cols
        self.n_nan = np.zeros(k, np.int64)
        self.n_pos_inf = np.zeros(k, np.int64)
        self.n_neg_inf = np.zeros(k, np.int64)
        self.n_negative = np.zeros(k, np.int64)
        self.n_parse_error = np.zeros(k, np.int64)
        self.min = np.full(k, np.inf)
        self.max = np.full(k, -np.inf)
        self.count = np.zeros(k, np.int64)      # sonlu değer sayısı
        self.mean = np.zeros(k)
        self.m2 = np.zeros(k)
        self.uniques = [set() for _ in range(k)]
        self.unique_overflow = np.zeros(k, bool)
        self.dtypes_seen = [set() for _ in range(k)]

    def update(self, arr):
        fin = np.isfinite(arr)
        self.n_nan += np.isnan(arr).sum(0)
        self.n_pos_inf += np.isposinf(arr).sum(0)
        self.n_neg_inf += np.isneginf(arr).sum(0)
        self.n_negative += (np.where(fin, arr, 0.0) < 0).sum(0)
        a = np.where(fin, arr, np.nan)
        with np.errstate(all="ignore"):
            cmin = np.nanmin(np.where(fin, arr, np.inf), 0)
            cmax = np.nanmax(np.where(fin, arr, -np.inf), 0)
            self.min = np.minimum(self.min, cmin)
            self.max = np.maximum(self.max, cmax)
            n_b = fin.sum(0)
            mean_b = np.where(n_b > 0, np.nansum(a, 0) / np.maximum(n_b, 1), 0.0)
            m2_b = np.nansum((a - mean_b) ** 2, 0)
            n_a = self.count
            n = n_a + n_b
            delta = mean_b - self.mean
            safe_n = np.maximum(n, 1)
            self.mean = np.where(n > 0, self.mean + delta * n_b / safe_n, 0.0)
            self.m2 = self.m2 + m2_b + delta ** 2 * n_a * n_b / safe_n
            self.count = n
        for j in range(arr.shape[1]):
            if self.unique_overflow[j]:
                continue
            u = np.unique(a[:, j][fin[:, j]])
            if len(u) > UNIQUE_CAP:
                self.unique_overflow[j] = True
                self.uniques[j] = set()
                continue
            self.uniques[j].update(u.tolist())
            if len(self.uniques[j]) > UNIQUE_CAP:
                self.unique_overflow[j] = True
                self.uniques[j] = set()

    def frame(self):
        std = np.where(self.count > 1, np.sqrt(self.m2 / np.maximum(self.count - 1, 1)), np.nan)
        n_unique = [f">{UNIQUE_CAP}" if o else str(len(u))
                    for u, o in zip(self.uniques, self.unique_overflow)]
        has_finite = self.count > 0
        return pd.DataFrame({
            "column": self.cols,
            "dtypes_seen": ["|".join(sorted(d)) for d in self.dtypes_seen],
            "n_nan": self.n_nan,
            "n_pos_inf": self.n_pos_inf,
            "n_neg_inf": self.n_neg_inf,
            "n_parse_error": self.n_parse_error,
            "n_negative": self.n_negative,
            "n_unique": n_unique,
            "min": np.where(has_finite, self.min, np.nan),
            "max": np.where(has_finite, self.max, np.nan),
            "mean": np.where(has_finite, self.mean, np.nan),
            "std": std,
            "constant": (~self.unique_overflow) & np.array([len(u) <= 1 for u in self.uniques]),
        })


def assign_role(col, label_col, excluded):
    if col == label_col:
        return "label"
    if col in excluded:
        return "excluded_config"
    if LEAKY_PATTERNS.search(col):
        return "excluded_leaky"
    if META_PATTERNS.search(col):
        return "split_metadata"
    return "feature"


# ----------------------------------------------------------------------------- ana akış
def main():
    ap = argparse.ArgumentParser(description="Aşama 03 veri denetimi (chunk'lı).")
    ap.add_argument("--config", default="configs/protocol.yaml")
    ap.add_argument("--csv", help="Varsayılan: protocol.yaml dataset.csv")
    ap.add_argument("--mapping", help="Varsayılan: protocol.yaml dataset.label_mapping")
    ap.add_argument("--out", default="results/audit")
    ap.add_argument("--nrows", type=int, default=None,
                    help="Yalnız ilk N satırı denetle (kesit denemesi; ör. 100000).")
    ap.add_argument("--chunksize", type=int, default=1_000_000)
    ap.add_argument("--inventory-only", action="store_true",
                    help="Yalnız manifest + ham etiket envanteri üret (mapping gerekmez).")
    ap.add_argument("--no-sha", action="store_true",
                    help="SHA-256'yı atla (yalnız kesit denemesi için; tam denetimde kullanma).")
    args = ap.parse_args()

    # Yalnız koşunun sonunda kullanılan paketler: uzun koşu boşa gitmesin diye baştan kontrol
    if not args.inventory_only:
        missing_pkgs = [p for p in ("pyarrow", "tabulate") if importlib.util.find_spec(p) is None]
        if missing_pkgs:
            sys.exit(f"[HATA] Eksik paket: {missing_pkgs}. Kur: pip install -r requirements.txt")

    with open(args.config, "rb") as f:
        cfg_bytes = f.read()
    cfg = yaml.safe_load(cfg_bytes.decode("utf-8"))
    ds = cfg["dataset"]
    csv_path = args.csv or ds["csv"]
    label_col = ds["label_col"]
    excluded = set(ds.get("excluded_cols") or [])
    classes = list(ds["classes"])
    mapping_path = args.mapping or ds["label_mapping"]

    os.makedirs(args.out, exist_ok=True)
    out = lambda name: os.path.join(args.out, name)
    interim_dir = os.path.join("data", "interim", os.path.basename(os.path.normpath(args.out)))
    t0 = time.time()

    if not os.path.exists(csv_path):
        sys.exit(f"[HATA] CSV bulunamadı: {csv_path}")

    # ---------------- Mapping (tam denetimde baştan yüklenir) ----------------
    mapping = None
    if not args.inventory_only:
        if not os.path.exists(mapping_path):
            sys.exit(f"[HATA] Mapping yok: {mapping_path}. Onay öncesi taslak için "
                     "--mapping configs/label_mapping_DRAFT.csv ver ya da --inventory-only kullan.")
        mapping = load_mapping(mapping_path, classes)
        key_to_cls = dict(zip(mapping["key"], mapping["main_class"]))
        cls_code = {c: i for i, c in enumerate(classes)}

    # ---------------- 1. Manifest ----------------
    manifest = {
        "run_id": datetime.now(timezone.utc).strftime("audit_%Y%m%dT%H%M%SZ"),
        "audited_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "git_commit": git_commit(),
        "config": args.config,
        "config_sha256": hashlib.sha256(cfg_bytes).hexdigest(),
        "file": os.path.basename(csv_path),
        "size_bytes": os.path.getsize(csv_path),
        "label_col": label_col,
        "excluded_cols_config": sorted(excluded),
        "mapping": None if args.inventory_only else mapping_path,
        "mapping_status": (None if args.inventory_only else
                           ("DRAFT - danışman onaysız" if "DRAFT" in os.path.basename(mapping_path).upper()
                            else "onaylı")),
        "label_matching": "case-insensitive (strip + upper)",
        "nrows_limit": args.nrows,
        "partial_audit": args.nrows is not None,
        "chunksize": args.chunksize,
    }
    if args.no_sha:
        manifest["sha256"] = None
        print("[1/8] SHA-256 atlandı (--no-sha).")
    else:
        print("[1/8] SHA-256 hesaplanıyor (tam dosya)...")
        manifest["sha256"] = sha256_file(csv_path)

    header = pd.read_csv(csv_path, nrows=0)
    columns = [c.strip() for c in header.columns]
    if len(set(columns)) != len(columns):
        sys.exit("[HATA] Boşluklar temizlendikten sonra tekrar eden sütun adı var.")
    if label_col not in columns:
        sys.exit(f"[HATA] Etiket sütunu '{label_col}' yok. Sütunlar: {columns}")
    missing_excl = sorted(excluded - set(columns))
    roles = pd.DataFrame({"column": columns,
                          "role": [assign_role(c, label_col, excluded) for c in columns]})
    features = roles.loc[roles.role == "feature", "column"].tolist()
    manifest.update({"n_cols": len(columns), "columns": columns,
                     "excluded_cols_missing_in_csv": missing_excl})
    print(f"      {len(columns)} sütun, {len(features)} aday feature. "
          f"Feature dışı: {roles.loc[roles.role != 'feature', 'column'].tolist()}")

    # ---------------- 2-6. Chunk'lı tek geçiş ----------------
    print("[2/8] CSV chunk'larla okunuyor (envanter + eşleme + kalite + hash)...")
    raw_counts = {}            # ham yazım -> n
    norm_counts = {}           # normalize etiket -> n
    raw_to_norm = {}
    sub_code = {}              # normalize etiket -> int16 kod
    stats = RunningStats(features)
    H1, H2, CLS, SUB, VALID = [], [], [], [], []
    n_rows = 0
    reader = pd.read_csv(csv_path, header=0, names=columns, chunksize=args.chunksize,
                         nrows=args.nrows, dtype={label_col: "string"}, low_memory=False,
                         usecols=[label_col] if args.inventory_only else None)
    for ci, ch in enumerate(reader):
        n = len(ch)
        raw = ch[label_col].astype("string")
        vc = raw.fillna("<NA>").value_counts()
        for k, v in vc.items():
            raw_counts[k] = raw_counts.get(k, 0) + int(v)
        lab = norm_label(raw)
        for r in vc.index:
            if r not in raw_to_norm:
                nl = r.strip().upper()
                raw_to_norm[r] = None if r == "<NA>" or nl == "" else nl
        vc2 = lab.fillna("<EMPTY>").value_counts()
        for k, v in vc2.items():
            norm_counts[k] = norm_counts.get(k, 0) + int(v)

        if args.inventory_only:
            n_rows += n
            print(f"      chunk {ci + 1}: {n_rows:,} satır ({time.time() - t0:,.0f} s)")
            continue

        # --- eşleme (büyük/küçük harf duyarsız); eşlenemeyen etiket -> DUR
        present = set(lab.dropna().unique())
        unmapped = sorted(present - set(key_to_cls))
        if unmapped:
            pd.Series(unmapped, name="raw_label_normalized").to_csv(out("UNMAPPED_LABELS.csv"), index=False)
            sys.exit(f"[DUR] chunk {ci + 1}: eşlenemeyen {len(unmapped)} etiket -> {out('UNMAPPED_LABELS.csv')}: "
                     f"{unmapped}. Danışmanla mapping'i tamamla; hiçbir aile sessizce dışlanmaz.")
        for k in present:
            sub_code.setdefault(k, len(sub_code))
        cls = lab.map(key_to_cls).map(cls_code).fillna(-1).astype("int8").to_numpy()
        sub = lab.map(sub_code).fillna(-1).astype("int16").to_numpy()

        # --- feature'lar: float64'e standardize; sayıya çevrilemeyen değerler sayılır
        X = ch[features]
        for j, c in enumerate(features):
            stats.dtypes_seen[j].add(str(X[c].dtype))
        nonnum = [c for c in features if not pd.api.types.is_numeric_dtype(X[c])]
        if nonnum:
            X = X.copy()
            for c in nonnum:
                before = X[c].notna()
                X[c] = pd.to_numeric(X[c], errors="coerce")
                stats.n_parse_error[features.index(c)] += int((before & X[c].isna()).sum())
        arr = X.to_numpy(dtype="float64", na_value=np.nan)
        stats.update(arr)
        row_finite = np.isfinite(arr).all(1)
        VALID.append(row_finite & (cls >= 0))

        # --- feature-only hash (tek eksik-değer temsili, -0.0 -> 0.0)
        arr = np.where(np.isfinite(arr), arr, np.nan) + 0.0
        Xh = pd.DataFrame(arr, columns=features)
        H1.append(pd.util.hash_pandas_object(Xh, index=False, hash_key=HASH_KEY_1).to_numpy())
        H2.append(pd.util.hash_pandas_object(Xh, index=False, hash_key=HASH_KEY_2).to_numpy())
        CLS.append(cls)
        SUB.append(sub)
        n_rows += n
        print(f"      chunk {ci + 1}: {n_rows:,} satır ({time.time() - t0:,.0f} s)")

    manifest["n_rows"] = int(n_rows)

    # ---------------- Envanter çıktıları ----------------
    inv = pd.DataFrame([{"raw_label": k, "normalized": raw_to_norm.get(k), "n": v}
                        for k, v in raw_counts.items()]).sort_values("n", ascending=False)
    inv["pct"] = (inv["n"] / max(n_rows, 1) * 100).round(4)
    inv.to_csv(out("raw_label_inventory.csv"), index=False)
    spell = inv.dropna(subset=["normalized"]).groupby("normalized")["raw_label"].nunique()
    case_variants = sorted(spell[spell > 1].index.tolist())
    empty_label = int(norm_counts.get("<EMPTY>", 0))
    manifest.update({"n_raw_labels_exact": int(len(raw_counts)),
                     "n_labels_normalized": int(len([k for k in norm_counts if k != "<EMPTY>"])),
                     "empty_label_rows": empty_label,
                     "labels_with_multiple_spellings": case_variants})
    print(f"      {len(raw_counts)} ham yazım, {manifest['n_labels_normalized']} normalize etiket, "
          f"boş etiket: {empty_label}")
    if args.inventory_only:
        manifest["elapsed_s"] = round(time.time() - t0, 1)
        with open(out("dataset_manifest.json"), "w", encoding="utf-8") as f:
            json.dump(manifest, f, indent=2, ensure_ascii=False)
        print("[OK] Envanter üretildi (results: raw_label_inventory.csv, dataset_manifest.json).")
        return

    # ---------------- Mapping doğrulaması ----------------
    print("[3/8] Etiket eşlemesi doğrulanıyor...")
    seen = set(k for k in norm_counts if k != "<EMPTY>")
    mv = mapping.copy()
    mv["seen_in_data"] = mv["key"].isin(seen)
    mv["n_rows"] = mv["key"].map(lambda k: norm_counts.get(k, 0))
    mv.drop(columns="key").to_csv(out("mapping_verification.csv"), index=False)
    not_seen = mv.loc[~mv.seen_in_data, "raw_label"].tolist()
    cls_all = np.concatenate(CLS) if CLS else np.empty(0, np.int8)
    present_cls = {classes[i] for i in np.unique(cls_all) if i >= 0}
    missing_cls = [c for c in classes if c not in present_cls]
    if not_seen:
        print(f"[UYARI] Mapping'de olup veride görülmeyen etiket(ler): {not_seen}")
    if missing_cls:
        print(f"[UYARI] Veride hiç bulunmayan hedef sınıf(lar): {missing_cls} -> danışmana bildir.")

    # ---------------- 4-5. Sütun sözlüğü ----------------
    print("[4/8] Feature sözlüğü yazılıyor...")
    q = stats.frame()
    roles.loc[roles.column.isin(q.loc[q.n_parse_error > 0, "column"]), "role"] = "non_numeric_review"
    fd = roles.merge(q, on="column", how="left")
    fd.to_csv(out("feature_dictionary.csv"), index=False)

    # ---------------- 6. Duplicate grupları ----------------
    print("[5/8] Hash'ler birleştiriliyor ve sıralanıyor...")
    h1 = np.concatenate(H1); h2 = np.concatenate(H2)
    sub_all = np.concatenate(SUB); valid = np.concatenate(VALID)
    del H1, H2, CLS, SUB, VALID
    n = len(h1)
    order = np.lexsort((h2, h1))                 # kararlı: eşitlikte satır sırası korunur
    h1s, h2s = h1[order], h2[order]
    new_grp = np.ones(n, bool)
    same_h1 = np.zeros(n, bool)
    if n > 1:
        same_h1[1:] = h1s[1:] == h1s[:-1]
        new_grp[1:] = ~same_h1[1:] | (h2s[1:] != h2s[:-1])
    gid_sorted = np.cumsum(new_grp) - 1
    gsize_g = np.bincount(gid_sorted)
    group_id = np.empty(n, np.int64); group_id[order] = gid_sorted
    dup_group_size = gsize_g[group_id].astype(np.int64)
    is_dup_extra = np.empty(n, bool); is_dup_extra[order] = ~new_grp   # ilk görülme hariç kopyalar
    collision_h1 = np.unique(h1s[new_grp & same_h1])
    collisions = int(len(collision_h1))
    del h1s, h2s, new_grp, same_h1, gid_sorted, order
    if collisions:
        print(f"[UYARI] {collisions} hash1 değerinde hash2 farklı (64-bit çakışma). "
              "Gruplar 128-bit anahtarla ayrıldı; manifestte kayıtlı.")

    # ---------------- 7. Çelişki ----------------
    print("[6/8] Duplicate / çelişki analizi...")
    multi = (dup_group_size > 1) & (cls_all >= 0)
    pairs = np.unique(group_id[multi] * 16 + cls_all[multi].astype(np.int64))
    n_cls_per_group = np.bincount(pairs // 16, minlength=len(gsize_g))
    conflict_g = n_cls_per_group > 1
    in_conflict = conflict_g[group_id]
    n_conflict_groups = int(conflict_g.sum())

    sub_names = {v: k for k, v in sub_code.items()}
    if n_conflict_groups:
        idx = np.flatnonzero(in_conflict)
        cdf = pd.DataFrame({"group_id": group_id[idx], "row_index": idx,
                            "main_class": [classes[c] if c >= 0 else "<NA>" for c in cls_all[idx]],
                            "raw_label": [sub_names.get(s, "<NA>") for s in sub_all[idx]]})
        g = cdf.groupby("group_id", sort=True)
        cg = pd.DataFrame({
            "n_rows": g.size(),
            "classes": g["main_class"].agg(lambda s: "|".join(sorted(set(s)))),
            "raw_labels": g["raw_label"].agg(lambda s: "|".join(sorted(set(s)))),
            "example_rows": g["row_index"].agg(lambda s: ",".join(map(str, s.head(5)))),
        }).reset_index()
        cg.to_csv(out("conflict_groups.csv"), index=False)
        pair_counts = cg["classes"].value_counts().rename_axis("classes").reset_index(name="n_groups")
        pair_counts.to_csv(out("conflict_class_pairs.csv"), index=False)
    else:
        pair_counts = pd.DataFrame(columns=["classes", "n_groups"])

    # Satır-grup eşlemesi (split aşamasında kullanılır; Git dışında)
    os.makedirs(interim_dir, exist_ok=True)
    rows_path = os.path.join(interim_dir, "row_feature_hash.parquet")
    pd.DataFrame({
        "row_index": np.arange(n, dtype=np.int64),
        "feature_hash_1": h1, "feature_hash_2": h2,
        "group_id": group_id, "dup_group_size": dup_group_size,
        "in_conflict_group": in_conflict, "valid": valid,
        # kod -1 (boş etiket) -> NaN
        "main_class": pd.Categorical.from_codes(cls_all.astype(np.int64), categories=classes),
    }).to_parquet(rows_path, index=False)

    # ---------------- 8. Zorunlu veri tablosu ----------------
    print("[7/8] Sınıf ve alt tür tabloları...")
    tbl = []
    for i, c in enumerate(classes):
        m = cls_all == i
        tbl.append({"class": c, "raw_n": int(m.sum()), "valid_n": int((m & valid).sum()),
                    "duplicate_n": int((m & is_dup_extra).sum()),
                    "conflict_n": int((m & in_conflict).sum()),
                    "n_raw_subtypes": int(len(np.unique(sub_all[m]))) if m.any() else 0})
    tbl = pd.DataFrame(tbl)
    tot = tbl.drop(columns="class").sum().to_dict()
    tbl = pd.concat([tbl, pd.DataFrame([{"class": "Toplam", **tot}])], ignore_index=True)
    tbl.to_csv(out("class_table.csv"), index=False)

    srows = []
    k2c = dict(zip(mapping["key"], mapping["main_class"]))
    for code in sorted(sub_names):
        m = sub_all == code
        srows.append({"raw_label": sub_names[code], "main_class": k2c.get(sub_names[code]),
                      "raw_n": int(m.sum()), "valid_n": int((m & valid).sum()),
                      "duplicate_n": int((m & is_dup_extra).sum()),
                      "conflict_n": int((m & in_conflict).sum())})
    subtype_tbl = pd.DataFrame(srows).sort_values(["main_class", "raw_n"], ascending=[True, False])
    subtype_tbl.to_csv(out("subtype_table.csv"), index=False)

    manifest.update({
        "n_features": int((fd.role == "feature").sum()),
        "feature_order": fd.loc[fd.role == "feature", "column"].tolist(),
        "roles": dict(zip(fd.column, fd.role)),
        "n_non_finite_rows": int((~valid & (cls_all >= 0)).sum()),
        "n_duplicate_groups": int((gsize_g > 1).sum()),
        "n_duplicate_extra_rows": int(is_dup_extra.sum()),
        "n_conflict_groups": n_conflict_groups,
        "n_rows_in_conflict_groups": int(in_conflict.sum()),
        "hash_collisions_detected": collisions,
        "hash_method": "pandas.util.hash_pandas_object x2 (keys: 2 sabit), float64, Inf->NaN, -0.0->0.0",
        "missing_target_classes": missing_cls,
        "mapping_labels_not_seen": not_seen,
        "row_feature_hash_file": rows_path.replace("\\", "/"),
        "elapsed_s": round(time.time() - t0, 1),
    })
    with open(out("dataset_manifest.json"), "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2, ensure_ascii=False)

    # ---------------- Markdown rapor ----------------
    print("[8/8] Rapor yazılıyor...")
    md = lambda d: d.to_markdown(index=False)
    fr = fd[fd.role == "feature"]
    flagged = fr[(fr.n_nan > 0) | (fr.n_pos_inf + fr.n_neg_inf > 0) | fr.constant.astype(bool)
                 | (fr.n_negative > 0) | (fr.n_parse_error > 0)]
    title = "# Veri denetimi raporu (Aşama 03)" + (f" — KESİT: ilk {args.nrows:,} satır" if args.nrows else "")
    lines = [
        title, "",
        f"- Run ID: `{manifest['run_id']}` | Git commit: `{manifest['git_commit']}` | Config SHA-256: `{manifest['config_sha256'][:16]}…`",
        f"- Dosya: `{manifest['file']}` | SHA-256: `{manifest['sha256']}`",
        f"- Boyut: {manifest['size_bytes']:,} byte | Denetlenen satır: {n_rows:,} | Sütun: {len(columns)}",
        f"- Mapping: `{mapping_path}` ({manifest['mapping_status']}); eşleme büyük/küçük harf duyarsız",
        f"- Ham yazım: {manifest['n_raw_labels_exact']} | Normalize etiket: {manifest['n_labels_normalized']} | Boş etiket: {empty_label}",
        f"- Birden fazla yazımı olan etiket: {case_variants or 'yok'}",
        f"- Model feature sayısı: {manifest['n_features']}",
        f"- Sonlu olmayan (NaN/Inf) içeren satır: {manifest['n_non_finite_rows']:,}",
        f"- Duplicate grup: {manifest['n_duplicate_groups']:,} | Fazla kopya satır: {manifest['n_duplicate_extra_rows']:,} "
        f"| Çelişkili grup: {n_conflict_groups:,} ({manifest['n_rows_in_conflict_groups']:,} satır) | 64-bit hash çakışması: {collisions}",
        f"- Veride bulunmayan hedef sınıf: {missing_cls or 'yok'}",
        f"- Mapping'de olup veride görülmeyen etiket: {not_seen or 'yok'}",
        f"- Süre: {manifest['elapsed_s']:,} s", "",
        "## Zorunlu veri tablosu", "", md(tbl), "",
        "Not: duplicate_n = aynı feature vektörünün ilk görülme dışındaki kopyaları. "
        "conflict_n = farklı ana sınıf taşıyan gruplardaki tüm satırlar. Hiçbir satır silinmedi.", "",
        "## Alt tür tablosu", "", md(subtype_tbl), "",
        "## Çelişkili grupların sınıf kombinasyonları", "",
        md(pair_counts.head(30).assign(classes=lambda d: d["classes"].str.replace("|", " + ", regex=False)))
        if len(pair_counts) else "_yok_", "",
        "## Model girdisinden çıkarılan / ayrı tutulan sütunlar", "",
        md(fd[fd.role != "feature"][["column", "role"]]) if (fd.role != "feature").any() else "_yok_", "",
        "## Sorunlu feature'lar (NaN / Inf / parse hatası / sabit / negatif)", "",
        md(flagged[["column", "n_nan", "n_pos_inf", "n_neg_inf", "n_parse_error", "n_negative",
                    "constant", "min", "max"]]) if len(flagged) else "_yok_", "",
        "Not: medyan burada hesaplanmaz; median imputation Aşama 05'te yalnız train üzerinde fit edilir.", "",
        "## Danışmana sorulacak kararlar", "",
        "- [ ] label_mapping onayı (taslaktan `configs/label_mapping.csv`'ye)",
        "- [ ] Çelişkili gruplar: karantina mı, aynı grupta tutma mı?",
        "- [ ] Aynı etiketli duplicate'ler: aynı split grubuna atama (önerilen) mı, silme mi?",
        "- [ ] NaN/Inf satırları: median imputation mı, dışlama mı?",
        "- [ ] Negatif değer içeren sütunlar fiziksel olarak mümkün mü?",
        "- [ ] Sabit sütunlar model girdisinden çıkarılsın mı?",
    ]
    with open(out("audit_report.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print(f"[OK] Rapor: {out('audit_report.md')} | satır-grup dosyası: {rows_path}")


if __name__ == "__main__":
    main()
