"""
Aşama 04 - Near-duplicate denetimi (yalnız ölçüm; split'i DEĞİŞTİRMEZ)

Soru  : val/test'teki feature vektörlerinin ne kadarının train'de neredeyse aynısı var?
Girdi : ham CSV (yalnız feature sütunları), Aşama 03 hash dosyası (yalnız satır no ve hash'ler),
        data/splits_v2/split_assignment.parquet (etiketsiz).
        Etiket sütunları ve data/splits_v2/private/ OKUNMAZ.
Ayar  : configs/protocol.yaml -> near_duplicate (seviyeler sonuç görülmeden sabitlendi).

Kullanım:
    # 1) 100k kesit denemesi (oranlar tam veriyi temsil etmez)
    python src/near_duplicate.py --audit-dir results/audit_v2_sample --split-dir results/04_split_v2_sample \
        --out results/04_split_v2_sample/near_duplicate --allow-partial
    # 2) Tam veri
    python src/near_duplicate.py

Yöntem:
  1. Her feature d anlamlı basamağa yuvarlanır (d = 6, 4, 3, 2) ve vektör data_audit.py ile aynı
     kurallarla hash'lenir: float64, sabit kolon sırası, Inf -> NaN, -0.0 -> 0.0, iki 64-bit hash.
  2. Yuvarlanmış hash'i karşı sette de bulunan vektörler "eşi var" sayılır.
     Yönler: val -> train, test -> train, test -> val.
  3. Birebir aynı vektörler aynı sonucu verdiği için her split grubundan bir temsilci yuvarlanır;
     satır sayıları grup boyutuyla ağırlıklandırılır.

İç kontroller (biri sağlanmazsa betik DURUR):
  - Dosya boyutu, sütunlar, satır sayısı, run_id ve split_assignment SHA-256 manifestlerle aynı.
  - Her split grubu tek sette ve tek hash değerinde.
  - Yuvarlamasız hash'lerin setler arası kesişimi 0.
  - CSV'den yeniden hesaplanan hash'ler Aşama 03 hash'leriyle satır satır aynı
    (hash kurallarını ve row_id eşleşmesini doğrular).

Sınırlar: birbirine çok yakın iki değer yuvarlama sınırının iki yanına düşebilir (eşleşme kaçar);
anlamlı basamak göreli bir ölçüdür, sıfıra yakın değerlerde modelin gördüğü benzerlikten katıdır.
Yüksek oran session sızıntısını kanıtlamaz, düşük oran da dışlamaz.

Çıktılar (results/04_split_v2/near_duplicate/): near_duplicate_overlap.csv, near_duplicate_levels.csv,
near_duplicate_report.md, near_duplicate_manifest.json. Rastgelelik içermez.
"""
import argparse
import hashlib
import importlib.util
import json
import os
import platform
import sys
import time
from datetime import datetime, timezone

import numpy as np
import pandas as pd
import yaml

from data_audit import HASH_KEY_1, HASH_KEY_2
from split_data import SPLITS, git, hardware, sha256_file

DIRECTIONS = [(1, 0), (2, 0), (2, 1)]             # (sorgu seti, aranan set)
POW10 = np.array([float(f"1e{i}") for i in range(301)])


# ----------------------------------------------------------------------------- yuvarlama ve hash
def round_sig(x, digits):
    """1 boyutlu float64 diziyi anlamlı basamağa yuvarlar; NaN ve 0 korunur (Inf beklenmez)."""
    out = x.copy()
    m = np.isfinite(x) & (x != 0)
    v = x[m]
    if len(v):
        exponent = np.floor(np.log10(np.abs(v))).astype(np.int64)
        shift = np.clip(digits - 1 - exponent, -300, 300)
        p = POW10[np.abs(shift)]
        # Yalnız pozitif üsler kullanılır: 10^-k ikilik tabanda tam gösterilemez
        out[m] = np.where(shift >= 0, np.round(v * p) / p, np.round(v / p) * p)
    return out + 0.0


def check_round_sig():
    """Bilinen değerlerle hızlı kontrol; uzun okumadan önce çalışır."""
    x = np.array([28401.3, 0.0012345, 9.996, -0.0178179, 100.0, 0.0, np.nan])
    expected = np.array([28400.0, 0.00123, 10.0, -0.0178, 100.0, 0.0, np.nan])
    if not np.array_equal(round_sig(x, 3), expected, equal_nan=True):
        sys.exit(f"[HATA] round_sig beklenen değeri vermiyor: {round_sig(x, 3)}")


def hash_pair(arr):
    """data_audit.py ile aynı: normalize edilmiş float64 matris -> iki bağımsız 64-bit hash."""
    df = pd.DataFrame(arr)
    return tuple(pd.util.hash_pandas_object(df, index=False, hash_key=k).to_numpy()
                 for k in (HASH_KEY_1, HASH_KEY_2))


# ----------------------------------------------------------------------------- eşleşme sayımı
def count_overlap(k1, k2, split, size):
    """Aynı (hash1, hash2) hücresine düşen vektörleri set yönlerine göre sayar.

    split ve size vektör başınadır (set kodu, satır sayısı). Döner: hücre sayısı, yön -> sayımlar.
    """
    order = np.lexsort((k2, k1))
    a, b = k1[order], k2[order]
    new = np.ones(len(a), bool)
    new[1:] = (a[1:] != a[:-1]) | (b[1:] != b[:-1])
    cell = np.empty(len(a), np.int64)
    cell[order] = np.cumsum(new) - 1
    n_cells = int(new.sum())
    present = np.zeros((n_cells, len(SPLITS)), bool)
    present[cell, split] = True

    res = {}
    for q, ref in DIRECTIONS:
        mq = split == q
        hit = mq & present[cell, ref]
        res[(q, ref)] = {"n_vectors": int(mq.sum()), "n_vectors_matched": int(hit.sum()),
                         "n_rows": int(size[mq].sum()), "n_rows_matched": int(size[hit].sum())}
    return n_cells, res


# ----------------------------------------------------------------------------- girdi kontrolleri
def read_json(path):
    if not os.path.exists(path):
        sys.exit(f"[HATA] Dosya yok: {path}")
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def check_config(nd):
    digits, primary = nd["significant_digits"], nd["primary_digits"]
    if nd["method"] != "round_significant_digits":
        sys.exit(f"[HATA] Desteklenmeyen yöntem: {nd['method']}")
    if (not all(type(d) is int and 1 <= d <= 15 for d in digits) or len(set(digits)) != len(digits)
            or primary not in digits):
        sys.exit(f"[HATA] near_duplicate ayarı geçersiz: {nd}")
    return digits, primary


def check_inputs(audit, split_man, csv_path, not_features):
    """Manifestler, CSV ve split birbirine ait mi? Feature sırasını ve split dosyasının yolunu döner."""
    if split_man["audit_run_id"] != audit["run_id"] or split_man["partial"] != audit["partial_audit"]:
        sys.exit(f"[DUR] Split ({split_man['audit_run_id']}) bu audit'ten ({audit['run_id']}) üretilmemiş.")
    if not os.path.exists(csv_path):
        sys.exit(f"[HATA] CSV bulunamadı: {csv_path}")
    if os.path.getsize(csv_path) != audit["size_bytes"]:
        sys.exit("[DUR] CSV boyutu audit manifestinden farklı; dosya değişmiş olabilir.")
    columns = [c.strip() for c in pd.read_csv(csv_path, nrows=0).columns]
    if columns != audit["columns"]:
        sys.exit("[DUR] CSV sütunları audit manifestinden farklı.")
    features = audit["feature_order"]
    leaked = sorted(set(features) & not_features)
    if leaked:
        sys.exit(f"[DUR] Feature listesinde etiket/dışlanan sütun var: {leaked}")

    hash_file, assign = audit["row_feature_hash_file"], split_man["files"]["split_assignment"]
    for p in (hash_file, assign["path"]):
        if not os.path.exists(p):
            sys.exit(f"[HATA] Dosya yok: {p}")
    if sha256_file(assign["path"]) != assign["sha256"]:
        sys.exit(f"[DUR] {assign['path']} SHA-256 değeri split manifestinden farklı.")
    return features, assign["path"]


def load_groups(assign_path, split_man, n_rows, h1, h2):
    """Her split grubundan bir temsilci seçer: satır no (artan), set kodu, grup boyutu."""
    df = pd.read_parquet(assign_path, columns=["row_id", "split", "group_id"])
    row_id, gid = df["row_id"].to_numpy(), df["group_id"].to_numpy()
    split = df["split"].astype(pd.CategoricalDtype(SPLITS)).cat.codes.to_numpy()
    del df
    n = len(row_id)
    if (n != split_man["n_rows_split"] or n + split_man["n_rows_excluded"] != n_rows
            or (split < 0).any() or row_id[0] < 0 or row_id[-1] >= n_rows or (np.diff(row_id) <= 0).any()):
        sys.exit("[DUR] split_assignment.parquet manifestle uyuşmuyor ya da row_id sıralı/benzersiz değil.")

    sizes = np.bincount(gid)
    first = np.full(len(sizes), -1, np.int64)
    first[gid[::-1]] = np.arange(n - 1, -1, -1)   # tekrar eden indekste son yazılan = ilk görülme
    if int((sizes > 0).sum()) != split_man["n_groups"]:
        sys.exit("[DUR] Grup sayısı split manifestinden farklı.")
    rep_of_row = first[gid]
    same = split == split[rep_of_row]
    for h in (h1, h2):
        same &= h[row_id] == h[row_id[rep_of_row]]
    if not same.all():
        sys.exit("[DUR] Birden fazla sete ya da hash değerine yayılan split grubu var.")

    rep = np.sort(first[sizes > 0])
    return row_id[rep], split[rep], sizes[gid[rep]]


# ----------------------------------------------------------------------------- ana akış
def main():
    ap = argparse.ArgumentParser(description="Aşama 04: near-duplicate denetimi (split'i değiştirmez).")
    ap.add_argument("--config", default="configs/protocol.yaml")
    ap.add_argument("--audit-dir", default="results/audit_v2")
    ap.add_argument("--split-dir", default="results/04_split_v2", help="split_manifest.json klasörü.")
    ap.add_argument("--out", default="results/04_split_v2/near_duplicate")
    ap.add_argument("--chunksize", type=int, default=1_000_000)
    ap.add_argument("--allow-partial", action="store_true", help="Kesit audit/split üzerinde denemeye izin ver.")
    args = ap.parse_args()
    t0 = time.time()

    # ---------------- 1. Kontroller (uzun okumadan önce) ----------------
    print("[1/5] Paket, ayar ve girdi kontrolleri...")
    missing = [p for p in ("pyarrow", "tabulate") if importlib.util.find_spec(p) is None]
    if missing:
        sys.exit(f"[HATA] Eksik paket: {missing}. Kur: pip install -r requirements.txt")
    import pyarrow as pa
    check_round_sig()

    with open(args.config, "rb") as f:
        cfg_bytes = f.read()
    cfg = yaml.safe_load(cfg_bytes.decode("utf-8"))
    ds = cfg["dataset"]
    digits, primary = check_config(cfg["near_duplicate"])

    audit = read_json(os.path.join(args.audit_dir, "dataset_manifest.json"))
    split_man = read_json(os.path.join(args.split_dir, "split_manifest.json"))
    if audit["partial_audit"] != args.allow_partial:
        sys.exit("[DUR] --allow-partial yalnız ve mutlaka kesit denemesinde kullanılır "
                 f"(audit kesit mi: {audit['partial_audit']}).")
    os.makedirs(args.out, exist_ok=True)
    out = lambda name: os.path.join(args.out, name)
    if os.path.exists(out("near_duplicate_manifest.json")) and not args.allow_partial:
        sys.exit(f"[DUR] {out('near_duplicate_manifest.json')} zaten var; tam veri sonucu korunur.")
    features, assign_path = check_inputs(audit, split_man, ds["csv"],
                                         {ds["label_col"], *(ds.get("excluded_cols") or [])})

    # ---------------- 2. Hash'ler ve split ----------------
    print("[2/5] Aşama 03 hash'leri ve split okunuyor (etiket sütunu okunmaz)...")
    hdf = pd.read_parquet(audit["row_feature_hash_file"],
                          columns=["row_index", "feature_hash_1", "feature_hash_2"])
    n_rows = audit["n_rows"]
    if len(hdf) != n_rows or not np.array_equal(hdf["row_index"].to_numpy(), np.arange(n_rows)):
        sys.exit("[DUR] Hash dosyasının satırları audit manifestiyle uyuşmuyor.")
    h1, h2 = hdf["feature_hash_1"].to_numpy(), hdf["feature_hash_2"].to_numpy()
    del hdf
    rep_row, rep_split, rep_size = load_groups(assign_path, split_man, n_rows, h1, h2)
    n_vec = len(rep_row)

    raw_cells, raw = count_overlap(h1[rep_row], h2[rep_row], rep_split, rep_size)
    if raw_cells != n_vec or any(r["n_vectors_matched"] for r in raw.values()):
        sys.exit(f"[DUR] İç kontrol: yuvarlamasız kesişim 0 olmalıydı. Hücre {raw_cells:,}, vektör {n_vec:,}, {raw}")
    print(f"      {n_vec:,} benzersiz vektör; yuvarlamasız kesişim 0 ({time.time() - t0:,.0f} s)")

    # ---------------- 3. CSV: doğrula, yuvarla, hash'le ----------------
    print("[3/5] CSV chunk'larla okunuyor (yalnız feature sütunları)...")
    keys = {d: (np.empty(n_vec, np.uint64), np.empty(n_vec, np.uint64)) for d in digits}
    start = 0
    reader = pd.read_csv(ds["csv"], header=0, names=audit["columns"], usecols=features,
                         chunksize=args.chunksize, nrows=audit["nrows_limit"], low_memory=False)
    for ci, ch in enumerate(reader):
        end = start + len(ch)
        if end > n_rows:
            sys.exit(f"[DUR] CSV'de audit'tekinden ({n_rows:,}) fazla satır var.")
        arr = ch[features].to_numpy(dtype="float64", na_value=np.nan)
        arr = np.where(np.isfinite(arr), arr, np.nan) + 0.0
        c1, c2 = hash_pair(arr)
        bad = np.flatnonzero((c1 != h1[start:end]) | (c2 != h2[start:end]))
        if len(bad):
            sys.exit(f"[DUR] İç kontrol: {len(bad):,} satırın hash'i Aşama 03'ten farklı "
                     f"(ilk row_id {start + bad[0]}).")
        lo, hi = np.searchsorted(rep_row, [start, end])
        sub = arr[rep_row[lo:hi] - start]
        del ch, arr
        if len(sub):
            for d in digits:
                rounded = np.column_stack([round_sig(sub[:, j], d) for j in range(sub.shape[1])])
                keys[d][0][lo:hi], keys[d][1][lo:hi] = hash_pair(rounded)
        start = end
        print(f"      chunk {ci + 1}: {start:,} satır ({time.time() - t0:,.0f} s)")
    if start != n_rows:
        sys.exit(f"[DUR] CSV'den {start:,} satır okundu, audit'te {n_rows:,}.")
    del h1, h2

    # ---------------- 4. Sayım ----------------
    print("[4/5] Seviye başına eşleşmeler sayılıyor...")
    level_rows, overlap_rows = [], []
    for d in [None, *digits]:
        if d is None:
            n_cells, res = raw_cells, raw
        else:
            n_cells, res = count_overlap(*keys.pop(d), rep_split, rep_size)
        level = "yuvarlamasız" if d is None else f"{d} basamak"
        level_rows.append({"level": level, "n_unique_vectors": n_cells,
                           "pct_of_original": round(n_cells / n_vec * 100, 4)})
        for (q, ref), r in res.items():
            overlap_rows.append({
                "level": level, "primary": d == primary, "query": SPLITS[q], "reference": SPLITS[ref],
                "n_rows": r["n_rows"], "n_rows_matched": r["n_rows_matched"],
                "pct_rows": round(r["n_rows_matched"] / r["n_rows"] * 100, 4),
                "n_vectors": r["n_vectors"], "n_vectors_matched": r["n_vectors_matched"],
                "pct_vectors": round(r["n_vectors_matched"] / r["n_vectors"] * 100, 4)})
        print(f"      {level}: tamam ({time.time() - t0:,.0f} s)")
    levels, overlap = pd.DataFrame(level_rows), pd.DataFrame(overlap_rows)
    levels.to_csv(out("near_duplicate_levels.csv"), index=False)
    overlap.to_csv(out("near_duplicate_overlap.csv"), index=False)

    # ---------------- 5. Rapor ve manifest ----------------
    print("[5/5] Rapor ve manifest...")
    now = datetime.now(timezone.utc)
    manifest = {
        "run_id": now.strftime("neardup_%Y%m%dT%H%M%SZ"),
        "created_at_utc": now.isoformat(timespec="seconds"),
        "git_commit": git("rev-parse", "HEAD"),
        "git_dirty_tracked": bool(git("status", "--porcelain", "--untracked-files=no")),
        "config": args.config, "config_sha256": hashlib.sha256(cfg_bytes).hexdigest(),
        "partial": audit["partial_audit"],
        "audit_run_id": audit["run_id"], "split_run_id": split_man["run_id"],
        "split_hash": split_man["split_hash"], "split_seed": split_man["seed"],
        "source_csv_sha256_from_audit": audit["sha256"],
        "method": cfg["near_duplicate"]["method"], "significant_digits": digits, "primary_digits": primary,
        "hash_method": audit["hash_method"], "n_features": len(features),
        "n_rows_csv": n_rows, "n_rows_split": int(rep_size.sum()), "n_unique_vectors": n_vec,
        "internal_checks": {"raw_overlap_zero": True, "row_hashes_equal_audit": True},
        "labels_read": False,
        "levels": level_rows, "overlap": overlap_rows,
        "hardware": hardware(),
        "versions": {"python": platform.python_version(), "numpy": np.__version__,
                     "pandas": pd.__version__, "pyarrow": pa.__version__},
        "elapsed_s": round(time.time() - t0, 1),
    }
    md = lambda t: t.to_markdown(index=False)
    lines = [
        "# Near-duplicate raporu (Aşama 04)" + (" — KESİT DENEMESİ, tam veriyi temsil etmez"
                                                if manifest["partial"] else ""), "",
        f"- Run ID: `{manifest['run_id']}` | Git commit: `{manifest['git_commit']}` | "
        f"Commit edilmemiş değişiklik: {'VAR' if manifest['git_dirty_tracked'] else 'yok'}",
        f"- Audit: `{audit['run_id']}` | Split: `{split_man['run_id']}` | Split hash: `{split_man['split_hash']}`",
        f"- Yöntem: {digits} anlamlı basamağa yuvarlama + çift hash | Ana seviye: {primary} basamak",
        f"- Satır: {manifest['n_rows_split']:,} | Benzersiz vektör: {n_vec:,} | Feature: {len(features)}",
        "- İç kontroller: yuvarlamasız kesişim 0; CSV hash'leri Aşama 03 ile satır satır aynı",
        "- Etiketler okunmadı; split değiştirilmedi",
        f"- Süre: {manifest['elapsed_s']:,} s", "",
        "## Karşı sette yuvarlanmış eşi bulunan satır ve vektörler", "", md(overlap), "",
        "query: eşi aranan set. reference: eşin arandığı set. pct_rows satırları, pct_vectors yuvarlama "
        "öncesi benzersiz vektörleri sayar.", "",
        "## Seviye başına kalan benzersiz vektör", "", md(levels), "",
        "## Sınırlılık", "",
        "Birbirine çok yakın iki değer yuvarlama sınırının iki yanına düşebilir; bu eşleşmeler sayılmaz. "
        "Anlamlı basamak göreli bir ölçüdür; sıfıra yakın değerlerde modelin ölçeklenmiş girdide gördüğü "
        "benzerlikten katıdır. Yüksek oran session sızıntısını kanıtlamaz, düşük oran dışlamaz.",
    ]
    with open(out("near_duplicate_report.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    # Manifest en son yazılır: varlığı koşunun eksiksiz tamamlandığını gösterir
    with open(out("near_duplicate_manifest.json"), "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2, ensure_ascii=False)
    print(f"[OK] Rapor: {out('near_duplicate_report.md')}")


if __name__ == "__main__":
    main()
