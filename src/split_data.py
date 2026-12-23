"""
Aşama 04 - %70 / %15 / %15 stratified group holdout (feature-hash gruplu)

Girdi : Aşama 03'ün satır-grup dosyası (data/interim/<audit>/row_feature_hash.parquet).
        Ham CSV okunmaz.
Ayar  : configs/protocol.yaml (split.seed, split.ratios, data_decisions, sınıflar).

Kullanım:
    # 1) 100k kesit denetimi üzerinde deneme (gerçek split DEĞİL)
    python src/split_data.py --audit-dir results/audit_v2_sample --allow-partial \
        --out results/04_split_v2_sample --splits-dir data/splits_v2_sample
    # 2) Gerçek split
    python src/split_data.py

Yöntem (protokol Bölüm 04):
  1. Etiketi boş satırlar dışlanır (danışman kararı); başka hiçbir satır silinmez.
  2. Birebir aynı feature vektörü = bir grup. Bir grup asla bölünmez.
  3. Hedefler (sınıf x çelişkili/çelişkisiz) katmanlarının her biri için satır sayısıyla kurulur;
     böylece çelişkili satırların payı da üç sette yakın tutulur.
  4. Çok satırlı gruplar büyükten küçüğe atanır (eşit boyutlar seed ile karıştırılır): önce
     grubun sığdığı setler, onların içinde göreli açığı en büyük olan seçilir.
  5. Tek satırlık gruplar sınıf içinde seed ile karıştırılıp kalan açığı tam kapatacak
     şekilde bölünür.
  6. Kontroller: row_id, feature hash ve grup kesişimi üç set çiftinde sıfır olmalı; her sınıf
     her sette bulunmalı. Sağlanmazsa betik DURUR ve split dosyası yazmaz.

Çıktılar:
  data/splits_v2/ (Git dışında, büyük)
    train_ids.csv, val_ids.csv, test_ids.csv   row_id = CSV'deki 0 tabanlı veri satırı sırası
    split_assignment.parquet                   row_id, split, group_id, in_conflict_group (etiketsiz)
    private/test_labels.parquet                test etiketleri; G3 onayına kadar AÇILMAZ
  results/04_split_v2/
    split_manifest.json, split_class_distribution.csv, split_summary.csv,
    largest_groups.csv, overlap_checks.json, excluded_rows.csv, split_report.md

Bu split yalnız birebir aynı feature vektörlerinin setler arasında paylaşılmasını önler;
session, cihaz, zaman ve near-duplicate sızıntısının dışlandığı iddia edilemez.
"""
import argparse
import hashlib
import importlib.util
import json
import os
import platform
import subprocess
import sys
import time
from datetime import datetime, timezone

import numpy as np
import pandas as pd
import yaml

SPLITS = ["train", "val", "test"]
PAIRS = [(0, 1), (0, 2), (1, 2)]


# ----------------------------------------------------------------------------- yardımcılar
def sha256_file(path, block=1 << 20):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(block), b""):
            h.update(chunk)
    return h.hexdigest()


def git(*cmd):
    try:
        return subprocess.check_output(["git", *cmd], text=True, stderr=subprocess.DEVNULL).strip()
    except Exception:
        return None


def hardware():
    info = {"os": platform.platform(), "cpu": platform.processor(), "cpu_count": os.cpu_count()}
    try:
        import psutil
        info["ram_gb"] = round(psutil.virtual_memory().total / 1e9, 2)
    except ImportError:
        info["ram_gb"] = None
    return info


def check_mapping(mapping_path, audit_dir):
    """Onaylı mapping var mı ve audit'te kullanılan eşlemeyle birebir aynı mı?"""
    if not os.path.exists(mapping_path):
        sys.exit(f"[HATA] Onaylı mapping yok: {mapping_path}")
    m = pd.read_csv(mapping_path, dtype=str).fillna("")
    if (m["approved_by"].str.strip() == "").any():
        sys.exit(f"[DUR] {mapping_path}: approved_by boş satır var; danışman onayı olmadan split yapılmaz.")
    approved = dict(zip(m["raw_label"].str.strip().str.upper(), m["main_class"]))
    used = pd.read_csv(os.path.join(audit_dir, "subtype_table.csv"), dtype=str)
    diff = [(r, c, approved.get(r)) for r, c in zip(used["raw_label"], used["main_class"])
            if approved.get(r) != c]
    if diff:
        sys.exit(f"[DUR] Audit'te kullanılan eşleme onaylı mapping'den farklı: {diff}. Audit'i tekrar çalıştır.")


# ----------------------------------------------------------------------------- atama
def assign_groups(cls, conflict, gid, ratios, n_classes, rng):
    """Her gruba bir set kodu (0=train, 1=val, 2=test) atar; kullanılmayan grup -1 kalır."""
    n_strata = 2 * n_classes                      # sınıf x (çelişkisiz, çelişkili)
    stratum = cls.astype(np.int64) + n_classes * conflict.astype(np.int64)
    sizes = np.bincount(gid)
    group_split = np.full(len(sizes), -1, np.int8)

    totals = np.bincount(stratum, minlength=n_strata).astype(float)
    target = ratios[:, None] * totals[None, :]
    inv = np.divide(1.0, target, out=np.zeros_like(target), where=target > 0).tolist()
    rem = target.tolist()                         # döngüde hızlı erişim için Python listesi

    # --- çok satırlı gruplar: (grup, katman) sayıları
    in_multi = sizes[gid] > 1
    key, cnt = np.unique(gid[in_multi] * n_strata + stratum[in_multi], return_counts=True)
    key_group, key_stratum = key // n_strata, key % n_strata
    if len(key):
        starts = np.flatnonzero(np.r_[True, key_group[1:] != key_group[:-1]])
        ends = np.r_[starts[1:], len(key)]
        groups = key_group[starts]
        perm = rng.permutation(len(groups))
        order = perm[np.argsort(-sizes[groups][perm], kind="stable")]
        starts, ends = starts.tolist(), ends.tolist()
        ks, kn = key_stratum.tolist(), cnt.tolist()
        chosen = np.empty(len(groups), np.int8)
        for g in order.tolist():
            span = range(starts[g], ends[g])
            best, best_score = 0, None
            for s in range(3):
                r, w = rem[s], inv[s]
                fits, deficit = True, 0.0
                for k in span:
                    c, n = ks[k], kn[k]
                    if n > r[c]:
                        fits = False
                    deficit += n * r[c] * w[c]
                score = (fits, deficit)
                if best_score is None or score > best_score:
                    best, best_score = s, score
            r = rem[best]
            for k in span:
                r[ks[k]] -= kn[k]
            chosen[g] = best
        group_split[groups] = chosen

    # --- tek satırlık gruplar: kalan açığı sınıf içinde tam kapat (hepsi çelişkisizdir)
    single = ~in_multi
    for c in range(n_classes):
        idx = np.flatnonzero(single & (cls == c))
        idx = idx[rng.permutation(len(idx))]
        n_val = min(max(int(round(rem[1][c])), 0), len(idx))
        n_test = min(max(int(round(rem[2][c])), 0), len(idx) - n_val)
        code = np.zeros(len(idx), np.int8)
        code[:n_val] = 1
        code[n_val:n_val + n_test] = 2
        group_split[gid[idx]] = code
    return group_split, sizes


# ----------------------------------------------------------------------------- kontroller
def hash_overlap(h1, h2, row_split, a, b):
    """group_id'den bağımsız kontrol: iki setin ortak (hash1, hash2) çifti sayısı."""
    common = np.intersect1d(np.unique(h1[row_split == a]), np.unique(h1[row_split == b]),
                            assume_unique=True)
    if not len(common):
        return 0
    hit = np.isin(h1, common)
    pa = set(zip(h1[hit & (row_split == a)].tolist(), h2[hit & (row_split == a)].tolist()))
    pb = set(zip(h1[hit & (row_split == b)].tolist(), h2[hit & (row_split == b)].tolist()))
    return len(pa & pb)


# ----------------------------------------------------------------------------- ana akış
def main():
    ap = argparse.ArgumentParser(description="Aşama 04: feature-hash gruplu stratified split.")
    ap.add_argument("--config", default="configs/protocol.yaml")
    ap.add_argument("--audit-dir", default="results/audit_v2")
    ap.add_argument("--out", default="results/04_split_v2")
    ap.add_argument("--splits-dir", default="data/splits_v2")
    ap.add_argument("--allow-partial", action="store_true",
                    help="Kesit denetimi üzerinde deneme yapmaya izin ver (gerçek split için kullanma).")
    ap.add_argument("--force", action="store_true",
                    help="Var olan split'in üzerine yaz. Eğitim başladıktan sonra KULLANMA.")
    args = ap.parse_args()
    t0 = time.time()

    missing = [p for p in ("pyarrow", "tabulate") if importlib.util.find_spec(p) is None]
    if missing:
        sys.exit(f"[HATA] Eksik paket: {missing}. Kur: pip install -r requirements.txt")
    import pyarrow as pa
    import pyarrow.csv as pacsv

    with open(args.config, "rb") as f:
        cfg_bytes = f.read()
    cfg = yaml.safe_load(cfg_bytes.decode("utf-8"))
    ds, sp, dec = cfg["dataset"], cfg["split"], cfg["data_decisions"]
    classes = list(ds["classes"])
    seed, tol = int(sp["seed"]), float(sp["ratio_tolerance_pp"])
    ratios = np.array([sp["ratios"][s] for s in SPLITS], float)

    expected = {"missing_label": "drop", "conflict_groups": "keep_same_group", "duplicates": "keep_same_group"}
    wrong = {k: dec.get(k) for k, v in expected.items() if dec.get(k) != v}
    if wrong or sp["method"] != "stratified_group_holdout" or sp["group"] != "feature_hash":
        sys.exit(f"[HATA] Bu betik yalnız onaylı kararları uygular; uyumsuz ayar: {wrong or sp}")
    if abs(ratios.sum() - 1) > 1e-9:
        sys.exit(f"[HATA] Oranların toplamı 1 değil: {ratios}")

    os.makedirs(args.out, exist_ok=True)
    out = lambda name: os.path.join(args.out, name)
    if os.path.exists(out("split_manifest.json")) and not args.force:
        sys.exit(f"[DUR] {out('split_manifest.json')} zaten var; split sabittir. "
                 "Bilerek yenilemek için --force kullan.")

    # ---------------- 1. Girdi ----------------
    print("[1/6] Audit çıktısı okunuyor...")
    with open(os.path.join(args.audit_dir, "dataset_manifest.json"), encoding="utf-8") as f:
        audit = json.load(f)
    if audit["partial_audit"] and not args.allow_partial:
        sys.exit("[DUR] Audit yalnız bir kesit üzerinde yapılmış. Tam denetim gerekli.")
    if not audit["partial_audit"] and args.allow_partial:
        sys.exit("[DUR] --allow-partial yalnız kesit denemesi içindir.")
    check_mapping(ds["label_mapping"], args.audit_dir)
    if audit["hash_collisions_detected"]:
        print(f"[UYARI] Audit'te {audit['hash_collisions_detected']} hash çakışması var; gruplar 128-bit anahtarlı.")

    df = pd.read_parquet(audit["row_feature_hash_file"],
                         columns=["row_index", "feature_hash_1", "feature_hash_2", "group_id",
                                  "in_conflict_group", "valid", "main_class"])
    if len(df) != audit["n_rows"]:
        sys.exit(f"[HATA] Satır sayısı audit ile uyuşmuyor: {len(df):,} / {audit['n_rows']:,}")
    unknown = set(df["main_class"].dropna().unique()) - set(classes)
    if unknown:
        sys.exit(f"[HATA] Parquet'te protocol.yaml'da olmayan sınıf var: {unknown}")
    # Kod sırası her zaman yaml'daki sınıf sırasıdır (Parquet kategori sırasına güvenilmez)
    cls = df["main_class"].astype(pd.CategoricalDtype(classes)).cat.codes.to_numpy()
    keep = cls >= 0
    excluded = df.loc[~keep, "row_index"].to_numpy()
    if len(excluded) != audit["empty_label_rows"]:
        sys.exit(f"[HATA] Dışlanan satır {len(excluded)}, audit'teki boş etiket {audit['empty_label_rows']}.")
    row_id = df["row_index"].to_numpy()[keep]
    h1 = df["feature_hash_1"].to_numpy()[keep]
    h2 = df["feature_hash_2"].to_numpy()[keep]
    gid = df["group_id"].to_numpy()[keep]
    conflict = df["in_conflict_group"].to_numpy()[keep]
    finite = df["valid"].to_numpy()[keep]         # False: Inf/NaN içerir; dışlanmaz, Aşama 05'te doldurulur
    cls = cls[keep]
    del df, keep
    n = len(row_id)
    print(f"      {n:,} satır split'e giriyor, {len(excluded)} satır dışlandı (boş etiket).")

    # ---------------- 2. Atama ----------------
    print("[2/6] Gruplar setlere atanıyor...")
    rng = np.random.default_rng(seed)
    group_split, sizes = assign_groups(cls, conflict, gid, ratios, len(classes), rng)
    row_split = group_split[gid]
    if (row_split < 0).any():
        sys.exit("[HATA] Atanmamış satır var.")
    print(f"      tamam ({time.time() - t0:,.0f} s)")

    # ---------------- 3. Kontroller ----------------
    print("[3/6] Kesişim ve sınıf kontrolleri...")
    checks = {}
    for a, b in PAIRS:
        ma, mb = row_split == a, row_split == b
        checks[f"{SPLITS[a]}-{SPLITS[b]}"] = {
            "row_id_overlap": int(len(np.intersect1d(row_id[ma], row_id[mb]))),
            "feature_hash_overlap": hash_overlap(h1, h2, row_split, a, b),
            "group_overlap": int(len(np.intersect1d(np.unique(gid[ma]), np.unique(gid[mb])))),
        }
    with open(out("overlap_checks.json"), "w", encoding="utf-8") as f:
        json.dump(checks, f, indent=2, ensure_ascii=False)
    if any(v for c in checks.values() for v in c.values()):
        sys.exit(f"[DUR] Setler arasında kesişim var: {checks}")

    k = len(classes)
    cell = row_split.astype(np.int64) * k + cls
    count = lambda mask=None: np.bincount(cell if mask is None else cell[mask], minlength=3 * k).reshape(3, k)
    n_rows, n_conf, n_nonfin = count(), count(conflict), count(~finite)
    absent = [(SPLITS[s], classes[c]) for s in range(3) for c in range(k) if n_rows[s, c] == 0]
    if absent:
        sys.exit(f"[DUR] Bazı sınıflar bazı setlerde yok: {absent}. Danışmana bildir.")
    # (grup, sınıf) çiftleri: set x sınıf başına benzersiz feature vektörü
    pair = np.unique(gid * k + cls)
    n_vec = np.bincount(group_split[pair // k].astype(np.int64) * k + pair % k, minlength=3 * k).reshape(3, k)
    del pair, cell

    # ---------------- 4. Tablolar ----------------
    print("[4/6] Dağılım tabloları...")
    cls_total = n_rows.sum(0)
    dist = pd.DataFrame([{
        "split": SPLITS[s], "class": classes[c], "n_rows": int(n_rows[s, c]),
        "pct_of_class": round(n_rows[s, c] / cls_total[c] * 100, 4),
        "target_pct": round(ratios[s] * 100, 4),
        "pct_within_split": round(n_rows[s, c] / n_rows[s].sum() * 100, 4),
        "n_unique_vectors": int(n_vec[s, c]),
        "n_conflict_rows": int(n_conf[s, c]),
        "conflict_pct": round(n_conf[s, c] / n_rows[s, c] * 100, 4),
        "n_non_finite_rows": int(n_nonfin[s, c]),
    } for s in range(3) for c in range(k)])
    dist["deviation_pp"] = (dist["pct_of_class"] - dist["target_pct"]).round(4)
    dist.to_csv(out("split_class_distribution.csv"), index=False)

    used_groups = sizes > 0
    summary = pd.DataFrame([{
        "split": SPLITS[s], "n_rows": int(n_rows[s].sum()),
        "actual_pct": round(n_rows[s].sum() / n * 100, 4), "target_pct": round(ratios[s] * 100, 4),
        "n_groups": int((used_groups & (group_split == s)).sum()),
        "largest_group": int(sizes[used_groups & (group_split == s)].max()),
        "n_conflict_rows": int(n_conf[s].sum()),
        "conflict_pct": round(n_conf[s].sum() / n_rows[s].sum() * 100, 4),
        "n_non_finite_rows": int(n_nonfin[s].sum()),
    } for s in range(3)])
    summary.to_csv(out("split_summary.csv"), index=False)

    top = np.argsort(-sizes, kind="stable")[:20]
    top_rows = np.isin(gid, top)
    top_cls = pd.DataFrame({"g": gid[top_rows], "c": cls[top_rows]}).drop_duplicates().sort_values(["g", "c"])
    names = top_cls.groupby("g")["c"].agg(lambda x: " + ".join(classes[i] for i in x)).to_dict()
    largest = pd.DataFrame([{"group_id": int(g), "n_rows": int(sizes[g]),
                             "split": SPLITS[group_split[g]], "classes": names[g]}
                            for g in top if sizes[g] > 0])
    largest.to_csv(out("largest_groups.csv"), index=False)
    pd.DataFrame({"row_id": excluded, "reason": "etiket boş"}).to_csv(out("excluded_rows.csv"), index=False)

    off = dist[dist["deviation_pp"].abs() > tol]
    if len(off):
        print(f"[UYARI] {len(off)} sınıf/set hücresi hedeften {tol} yüzde puandan fazla sapıyor; "
              "oranları danışmana bildir (rapora bak).")

    # ---------------- 5. Split dosyaları ----------------
    print("[5/6] Split dosyaları yazılıyor...")
    private = os.path.join(args.splits_dir, "private")
    os.makedirs(private, exist_ok=True)
    files = {}
    for s, name in enumerate(SPLITS):
        path = os.path.join(args.splits_dir, f"{name}_ids.csv")
        pacsv.write_csv(pa.table({"row_id": row_id[row_split == s]}), path)
        files[f"{name}_ids"] = path
    files["split_assignment"] = os.path.join(args.splits_dir, "split_assignment.parquet")
    pd.DataFrame({"row_id": row_id, "split": pd.Categorical.from_codes(row_split, categories=SPLITS),
                  "group_id": gid, "in_conflict_group": conflict}).to_parquet(files["split_assignment"], index=False)
    files["test_labels_private"] = os.path.join(private, "test_labels.parquet")
    mt = row_split == 2
    pd.DataFrame({"row_id": row_id[mt], "main_class": pd.Categorical.from_codes(cls[mt], categories=classes)}
                 ).to_parquet(files["test_labels_private"], index=False)

    # Dosya biçiminden bağımsız split kimliği: (row_id, set kodu) dizileri
    split_hash = hashlib.sha256(row_id.astype("<i8").tobytes() + row_split.astype("<i1").tobytes()).hexdigest()

    # ---------------- 6. Manifest ve rapor ----------------
    print("[6/6] Manifest ve rapor...")
    now = datetime.now(timezone.utc)
    manifest = {
        "run_id": now.strftime("split_%Y%m%dT%H%M%SZ"),
        "created_at_utc": now.isoformat(timespec="seconds"),
        "git_commit": git("rev-parse", "HEAD"),
        "git_dirty_tracked": bool(git("status", "--porcelain", "--untracked-files=no")),
        "config": args.config, "config_sha256": hashlib.sha256(cfg_bytes).hexdigest(),
        "mapping_sha256": sha256_file(ds["label_mapping"]),
        "source_csv_sha256": audit["sha256"], "audit_run_id": audit["run_id"],
        "partial": audit["partial_audit"],
        "seed": seed, "method": sp["method"], "group": sp["group"],
        "target_ratios": dict(zip(SPLITS, ratios.tolist())),
        "actual_ratios": {SPLITS[s]: float(n_rows[s].sum() / n) for s in range(3)},
        "n_rows_split": n, "n_rows_excluded": int(len(excluded)),
        "n_groups": int(used_groups.sum()),
        "cells_over_tolerance": int(len(off)), "ratio_tolerance_pp": tol,
        "overlap_checks": checks,
        "row_id_definition": "CSV'deki 0 tabanlı veri satırı sırası (başlık hariç)",
        "split_hash": split_hash,
        "files": {key: {"path": p.replace("\\", "/"), "sha256": sha256_file(p)} for key, p in files.items()},
        "not_excluded_leakage": ["session", "device", "temporal", "near-duplicate"],
        "hardware": hardware(),
        "versions": {"python": platform.python_version(), "numpy": np.__version__,
                     "pandas": pd.__version__, "pyarrow": pa.__version__},
        "elapsed_s": round(time.time() - t0, 1),
    }

    md = lambda d: d.to_markdown(index=False)
    title = "# Split raporu (Aşama 04)" + (" — KESİT DENEMESİ, gerçek split değil" if manifest["partial"] else "")
    lines = [
        title, "",
        f"- Run ID: `{manifest['run_id']}` | Git commit: `{manifest['git_commit']}` | "
        f"Commit edilmemiş değişiklik: {'VAR' if manifest['git_dirty_tracked'] else 'yok'}",
        f"- Audit: `{audit['run_id']}` | Kaynak CSV SHA-256: `{audit['sha256']}`",
        f"- Seed: {seed} | Yöntem: {sp['method']} | Grup: {sp['group']}",
        f"- Split hash: `{split_hash}`",
        f"- Satır: {n:,} | Dışlanan (boş etiket): {len(excluded)} | Grup: {manifest['n_groups']:,}",
        f"- Süre: {manifest['elapsed_s']:,} s", "",
        "## Set özeti", "", md(summary), "",
        "## Sınıf dağılımı", "", md(dist), "",
        f"Hedeften {tol} yüzde puandan fazla sapan hücre: {len(off)}", "",
        "## Kesişim kontrolleri", "",
        md(pd.DataFrame([{"pair": p, **c} for p, c in checks.items()])), "",
        "## En büyük 20 grup", "", md(largest), "",
        "## Sınırlılık", "",
        "Bu split yalnız birebir aynı feature vektörlerinin setler arasında paylaşılmasını önler. "
        "CSV'de kaynak bilgisi olmadığı için session, cihaz ve zaman sızıntısı dışlanamaz; "
        "near-duplicate denetimi yapılmadı.",
    ]
    with open(out("split_report.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    # Manifest en son yazılır: varlığı split'in eksiksiz tamamlandığını gösterir
    with open(out("split_manifest.json"), "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2, ensure_ascii=False)
    print(f"[OK] Rapor: {out('split_report.md')} | split hash: {split_hash[:16]}…")


if __name__ == "__main__":
    main()
