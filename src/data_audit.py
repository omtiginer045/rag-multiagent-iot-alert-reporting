"""
Aşama 03 - Veri denetimi (data audit)

Kullanım:
    python src/data_audit.py --csv data/raw/ciciot2023.csv --label-col label \
        --mapping configs/label_mapping.csv --out results/audit

Ne yapar (protokol Bölüm 03):
  1. CSV'nin SHA-256, boyut, satır/sütun sayısı ve veri tiplerini kaydeder.
  2. Ham etiket envanterini çıkarır (8 sınıfa eşlemeden ÖNCE).
  3. Ham etiketleri label_mapping.csv ile 8 ana sınıfa eşler; eşlenemeyen etiket
     varsa DURUR (hiçbir aile sessizce dışlanmaz).
  4. NaN, +/-Inf, sabit sütun, sayısal olmayan sütun, negatif değer kontrolü.
  5. Hedefi ifşa edebilecek sütunları işaretler (etiket, id, index, dosya adı...).
  6. Feature-only hash (etiket hariç, sabit kolon sırası, float64) ile birebir
     duplicate grupları bulur; hash çakışmasını gerçek değerlerle doğrular.
  7. Aynı feature vektörü farklı etiket taşıyorsa çelişkili grup olarak raporlar
     (otomatik çoğunluk etiketi VERMEZ, hiçbir satırı silmez).
  8. Zorunlu veri tablosunu (Ham N / Geçerli N / Duplicate N / Çelişki N) üretir.

Bu betik veriyi DEĞİŞTİRMEZ ve SİLMEZ; yalnız rapor üretir. Dışlama/karantina
kararları danışman onayıyla sonraki adımda verilir.
"""
import argparse
import hashlib
import json
import os
import re
import sys
from datetime import datetime, timezone

import numpy as np
import pandas as pd

TARGET_CLASSES = ["Benign", "DDoS", "DoS", "Mirai", "Recon",
                  "Spoofing", "Web-Based", "Brute Force"]

LEAKY_PATTERNS = re.compile(
    r"(label|class|attack|target|^id$|_id$|row.?index|^index$|unnamed|file|filename|source)",
    re.IGNORECASE)
META_PATTERNS = re.compile(r"(time|timestamp|date|device|mac|src.?ip|dst.?ip|^ip|session|pcap|capture)",
                           re.IGNORECASE)


def sha256_file(path, block=1 << 20):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(block), b""):
            h.update(chunk)
    return h.hexdigest()


def load_mapping(path):
    m = pd.read_csv(path, dtype=str).fillna("")
    need = {"raw_label", "main_class"}
    if not need.issubset(m.columns):
        sys.exit(f"[HATA] {path} şu sütunları içermeli: {need}")
    bad = set(m["main_class"]) - set(TARGET_CLASSES)
    if bad:
        sys.exit(f"[HATA] Mapping'de tanımsız ana sınıf: {bad}. İzinli: {TARGET_CLASSES}")
    dup = m["raw_label"][m["raw_label"].duplicated()]
    if len(dup):
        sys.exit(f"[HATA] Mapping'de tekrar eden ham etiket: {list(dup)}")
    return dict(zip(m["raw_label"], m["main_class"]))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--csv", required=True)
    ap.add_argument("--label-col", default="label")
    ap.add_argument("--mapping", default="configs/label_mapping.csv")
    ap.add_argument("--out", default="results/audit")
    ap.add_argument("--inventory-only", action="store_true",
                    help="Yalnız manifest + ham etiket envanteri üret (mapping hazır değilken).")
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)
    out = lambda name: os.path.join(args.out, name)

    # ---------------- 1. Dosya manifesti ----------------
    print("[1/8] SHA-256 hesaplanıyor...")
    manifest = {
        "file": os.path.basename(args.csv),
        "sha256": sha256_file(args.csv),
        "size_bytes": os.path.getsize(args.csv),
        "audited_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "label_col": args.label_col,
    }
    print("[2/8] CSV okunuyor...")
    df = pd.read_csv(args.csv, low_memory=False)
    df.columns = [c.strip() for c in df.columns]
    if args.label_col not in df.columns:
        sys.exit(f"[HATA] Etiket sütunu '{args.label_col}' yok. Sütunlar: {list(df.columns)[:60]}")
    manifest.update({"n_rows": int(len(df)), "n_cols": int(df.shape[1]),
                     "columns": list(df.columns),
                     "dtypes": {c: str(t) for c, t in df.dtypes.items()}})

    # ---------------- 2. Ham etiket envanteri ----------------
    raw = df[args.label_col].astype("string").str.strip()
    empty_label = int(raw.isna().sum() + (raw == "").sum())
    inv = raw.value_counts(dropna=False).rename_axis("raw_label").reset_index(name="n")
    inv["pct"] = (inv["n"] / len(df) * 100).round(4)
    inv.to_csv(out("raw_label_inventory.csv"), index=False)
    manifest["n_raw_labels"] = int(inv.shape[0])
    manifest["empty_label_rows"] = empty_label
    with open(out("dataset_manifest.json"), "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2, ensure_ascii=False)
    print(f"      {inv.shape[0]} farklı ham etiket, boş etiket: {empty_label}")
    if args.inventory_only:
        print("[OK] Envanter üretildi. label_mapping.csv'yi doldurup tekrar çalıştır.")
        return

    # ---------------- 3. 8 sınıfa eşleme ----------------
    print("[3/8] Etiket eşlemesi kontrol ediliyor...")
    mapping = load_mapping(args.mapping)
    unmapped = sorted(set(raw.dropna().unique()) - set(mapping))
    if unmapped:
        pd.Series(unmapped, name="raw_label").to_csv(out("UNMAPPED_LABELS.csv"), index=False)
        sys.exit(f"[DUR] Eşlenemeyen {len(unmapped)} etiket var -> {out('UNMAPPED_LABELS.csv')}. "
                 "Danışmanla mapping'i tamamla; hiçbir aile sessizce dışlanmaz.")
    main_cls = raw.map(mapping)
    missing_cls = [c for c in TARGET_CLASSES if c not in set(main_cls.dropna())]
    if missing_cls:
        print(f"[UYARI] Veride hiç bulunmayan hedef sınıf(lar): {missing_cls} -> danışmana bildir.")

    # ---------------- 4. Sütun sınıflandırması ----------------
    print("[4/8] Sütunlar sınıflandırılıyor...")
    rows = []
    for c in df.columns:
        if c == args.label_col:
            role = "label"
        elif LEAKY_PATTERNS.search(c):
            role = "excluded_leaky"
        elif META_PATTERNS.search(c):
            role = "split_metadata"
        elif pd.api.types.is_numeric_dtype(df[c]):
            role = "feature"
        else:
            role = "non_numeric_review"
        rows.append((c, role))
    roles = pd.DataFrame(rows, columns=["column", "role"])
    features = roles.loc[roles.role == "feature", "column"].tolist()

    # ---------------- 5. Kalite kontrolleri ----------------
    print("[5/8] Kalite kontrolleri (NaN/Inf/sabit/negatif)...")
    X = df[features].astype("float64")
    arr = X.to_numpy()
    q = pd.DataFrame({
        "column": features,
        "dtype": [str(df[c].dtype) for c in features],
        "n_nan": np.isnan(arr).sum(0),
        "n_pos_inf": np.isposinf(arr).sum(0),
        "n_neg_inf": np.isneginf(arr).sum(0),
        "n_negative": (np.nan_to_num(arr, nan=0, posinf=0, neginf=0) < 0).sum(0),
        "n_unique": [X[c].nunique(dropna=True) for c in features],
        "min": np.nanmin(np.where(np.isfinite(arr), arr, np.nan), 0),
        "median": np.nanmedian(np.where(np.isfinite(arr), arr, np.nan), 0),
        "max": np.nanmax(np.where(np.isfinite(arr), arr, np.nan), 0),
    })
    q["constant"] = q["n_unique"] <= 1
    roles = roles.merge(q, on="column", how="left")
    roles.to_csv(out("feature_dictionary.csv"), index=False)

    # Geçerli satır: etiket dolu, tüm feature'lar sonlu
    row_finite = np.isfinite(arr).all(1)
    valid = main_cls.notna().to_numpy() & row_finite

    # ---------------- 6. Feature-only hash ----------------
    print("[6/8] Feature-only hash ve duplicate grupları...")
    Xh = X.copy()
    Xh = Xh.replace([np.inf, -np.inf], np.nan)      # tek eksik-değer temsili
    Xh = Xh + 0.0                                    # -0.0 -> 0.0
    fhash = pd.util.hash_pandas_object(Xh, index=False).to_numpy()
    work = pd.DataFrame({"row_index": np.arange(len(df)), "feature_hash": fhash,
                         "raw_label": raw.to_numpy(), "main_class": main_cls.to_numpy()})
    gsize = work.groupby("feature_hash")["row_index"].transform("size")
    multi = work[gsize > 1]

    # Çakışma doğrulaması: aynı hash'li satırlar gerçekten aynı mı?
    collisions = 0
    if len(multi):
        sub = Xh.iloc[multi["row_index"].to_numpy()].copy()
        sub["_h"] = multi["feature_hash"].to_numpy()
        nuniq = sub.drop_duplicates().groupby("_h").size()
        collisions = int((nuniq > 1).sum())
    manifest["hash_collisions_detected"] = collisions
    if collisions:
        print(f"[UYARI] {collisions} hash grubunda gerçek değerler farklı (çakışma). Elle incele.")

    # ---------------- 7. Duplicate ve çelişki ----------------
    print("[7/8] Duplicate / çelişki analizi...")
    g = multi.groupby("feature_hash")
    n_cls = g["main_class"].nunique()
    conflict_hashes = set(n_cls[n_cls > 1].index)
    work["dup_group_size"] = gsize.to_numpy()
    work["is_duplicate_extra"] = work.duplicated("feature_hash", keep="first").to_numpy() & (gsize > 1).to_numpy()
    work["in_conflict_group"] = work["feature_hash"].isin(conflict_hashes)

    if conflict_hashes:
        cg = (work[work.in_conflict_group]
              .groupby("feature_hash")
              .agg(n_rows=("row_index", "size"),
                   classes=("main_class", lambda s: "|".join(sorted(s.dropna().unique()))),
                   raw_labels=("raw_label", lambda s: "|".join(sorted(s.dropna().unique()))),
                   example_rows=("row_index", lambda s: ",".join(map(str, s.head(5))))))
        cg.reset_index().to_csv(out("conflict_groups.csv"), index=False)
    # Satır-grup eşlemesi split aşamasında kullanılacak
    work[["row_index", "feature_hash", "dup_group_size", "in_conflict_group"]].to_csv(
        out("row_feature_hash.csv.gz"), index=False, compression="gzip")

    # ---------------- 8. Zorunlu veri tablosu ----------------
    print("[8/8] Sınıf tablosu ve rapor...")
    work["valid"] = valid
    tbl = []
    for c in TARGET_CLASSES:
        m = work.main_class == c
        tbl.append({"class": c,
                    "raw_n": int(m.sum()),
                    "valid_n": int((m & work.valid).sum()),
                    "duplicate_n": int((m & work.is_duplicate_extra).sum()),
                    "conflict_n": int((m & work.in_conflict_group).sum()),
                    "n_raw_subtypes": int(work.loc[m, "raw_label"].nunique())})
    tbl = pd.DataFrame(tbl)
    tot = tbl.drop(columns="class").sum().to_dict()
    tbl = pd.concat([tbl, pd.DataFrame([{"class": "Toplam", **tot}])], ignore_index=True)
    tbl.to_csv(out("class_table.csv"), index=False)

    with open(out("dataset_manifest.json"), "w", encoding="utf-8") as f:
        manifest.update({"n_features": len(features),
                         "n_excluded_leaky": int((roles.role == "excluded_leaky").sum()),
                         "n_split_metadata": int((roles.role == "split_metadata").sum()),
                         "n_non_finite_rows": int((~row_finite).sum()),
                         "n_duplicate_groups": int(multi["feature_hash"].nunique()),
                         "n_conflict_groups": len(conflict_hashes),
                         "missing_target_classes": missing_cls})
        json.dump(manifest, f, indent=2, ensure_ascii=False)

    # ---------------- Markdown rapor ----------------
    def md(df_):
        return df_.to_markdown(index=False)
    fr = roles[roles.role == "feature"].copy()
    fr["constant"] = fr["constant"].astype(bool)
    flagged = fr[(fr.n_nan > 0) | (fr.n_pos_inf + fr.n_neg_inf > 0) |
                 fr.constant | (fr.n_negative > 0)]
    lines = [
        "# Veri denetimi raporu (Aşama 03)", "",
        f"- Dosya: `{manifest['file']}`",
        f"- SHA-256: `{manifest['sha256']}`",
        f"- Boyut: {manifest['size_bytes']:,} byte | Satır: {manifest['n_rows']:,} | Sütun: {manifest['n_cols']}",
        f"- Denetim zamanı (UTC): {manifest['audited_at_utc']}",
        f"- Ham etiket sayısı: {manifest['n_raw_labels']} | Boş etiket: {empty_label}",
        f"- Model feature sayısı: {len(features)}",
        f"- Sonlu olmayan (NaN/Inf) içeren satır: {manifest['n_non_finite_rows']:,}",
        f"- Duplicate grup: {manifest['n_duplicate_groups']:,} | Çelişkili grup: {len(conflict_hashes):,} | Hash çakışması: {collisions}",
        f"- Veride bulunmayan hedef sınıf: {missing_cls or 'yok'}", "",
        "## Zorunlu veri tablosu", "", md(tbl), "",
        "Not: duplicate_n = aynı feature vektörünün ilk görülme dışındaki kopyaları. "
        "conflict_n = farklı ana sınıf taşıyan gruplardaki tüm satırlar. Hiçbir satır silinmedi.", "",
        "## Model girdisinden çıkarılan / ayrı tutulan sütunlar", "",
        md(roles[roles.role != "feature"][["column", "role"]]) if (roles.role != "feature").any() else "_yok_", "",
        "## Sorunlu feature'lar (NaN / Inf / sabit / negatif)", "",
        md(flagged[["column", "n_nan", "n_pos_inf", "n_neg_inf", "n_negative", "constant", "min", "max"]])
        if len(flagged) else "_yok_", "",
        "## Danışmana sorulacak kararlar", "",
        "- [ ] label_mapping.csv onayı",
        "- [ ] Çelişkili gruplar: karantina mı, aynı grupta tutma mı?",
        "- [ ] Aynı etiketli duplicate'ler: aynı split grubuna atama (önerilen) mı, silme mi?",
        "- [ ] NaN/Inf satırları: median imputation mı, dışlama mı?",
        "- [ ] Negatif değer içeren sütunlar fiziksel olarak mümkün mü?",
        "- [ ] Sabit sütunlar model girdisinden çıkarılsın mı?",
    ]
    with open(out("audit_report.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    print(f"[OK] Rapor: {out('audit_report.md')}")


if __name__ == "__main__":
    main()
