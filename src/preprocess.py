"""
Aşama 05 - Ön işleme: median imputation + StandardScaler (yalnız TRAIN üzerinde fit)

Girdi : ham CSV, Aşama 03 manifesti, Aşama 04 split'i (data/splits_v2/split_assignment.parquet).
Ayar  : configs/protocol.yaml (preprocessing, data_decisions, sınıflar).

Kullanım:
    # 1) 100k kesit denemesi (çıktılar otomatik olarak *_sample klasörlerine gider)
    python src/preprocess.py --audit-dir results/audit_v2_sample --split-dir results/04_split_v2_sample --allow-partial
    # 2) Tam veri
    python src/preprocess.py

Test seti: Test satırları her chunk okunur okunmaz atılır. Test etiketleri eşlenmez, sayılmaz ve yazılmaz;
test feature'ları hiçbir hesaba girmez. data/splits_v2/private/ OKUNMAZ. Test, G3 onayından sonra burada
kaydedilen kilitli nesnelerle dönüştürülür (danışman kararı, 2026-12-22).

Yöntem:
  1. Train ve validation satırları CSV'den ayrılır. Inf -> NaN; negatif IAT -> NaN (danışman kararları).
  2. Median, train'in bütün satırlarından sütun sütun ve tam (yaklaşık değil) hesaplanır.
  3. StandardScaler, eksikleri doldurulmuş train üzerinde fit edilir.
  4. Train ve validation aynı nesnelerle dönüştürülür ve float32 yazılır.
  Satır silinmez, eklenmez, yeniden örneklenmez; sınıf ağırlığı hesaplanmaz. Feature selection yoktur.
  Dosyalar CSV satır sırasındadır; karıştırma eğitim sırasında yapılır.

İç kontroller (biri sağlanmazsa betik DURUR):
  - CSV, sütunlar, audit, split ve onaylı etiket eşlemesi birbirine ait.
  - Set x sınıf satır sayıları ve Inf/NaN'lı satır sayıları Aşama 04 tablosuyla aynı.
  - Scaler'ın ortalama ve varyansı doğrudan hesapla aynı.
  - Yazılan dosyalar geri okunduğunda: satır ve sınıf sayıları doğru, NaN/Inf yok, train ortalaması 0 ve
    standart sapması 1, tensor şekilleri (N,F) ve (N,F,1), etiket kodları 0..7.
  - Kaydedilen .pkl dosyaları geri yüklendiğinde aynı parametreleri verir.

Çıktılar:
  artifacts/preprocess_v2/    imputer.pkl, scaler.pkl, preprocess_params.json, label_encoder.json, feature_order.json
  data/processed_v2/          train.parquet, val.parquet (row_id, y, 39 feature; Git dışında)
  results/05_preprocess_v2/   feature_stats.csv, class_counts.csv, preprocess_report.md, preprocess_manifest.json
Rastgelelik içermez.
"""
import argparse
import hashlib
import importlib.util
import json
import os
import pickle
import platform
import shutil
import sys
import time
from datetime import datetime, timezone

import numpy as np
import pandas as pd
import yaml

from data_audit import load_mapping, norm_label
from split_data import SPLITS, check_mapping, git, hardware, sha256_file

SETS = SPLITS[:2]                # yalnız train ve val; test bu betikte işlenmez
IAT = "IAT"
MIN_FREE_GB = 20                 # tam veride geçici float64 + işlenmiş float32 dosyaları için
TOL = 1e-3                       # yazılan train verisinde ortalama 0 / std 1 toleransı


# ----------------------------------------------------------------------------- yardımcılar
def read_json(path):
    if not os.path.exists(path):
        sys.exit(f"[HATA] Dosya yok: {path}")
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def write_json(obj, path):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, indent=2, ensure_ascii=False)


def clean(X, iat_col):
    """Danışman kararları: Inf -> NaN, negatif IAT -> NaN. Döner: matris, Inf/NaN'lı satırlar, negatif IAT sayısı."""
    X = np.where(np.isfinite(X), X, np.nan)
    non_finite = np.isnan(X).any(1)
    negative = X[:, iat_col] < 0
    X[negative, iat_col] = np.nan
    return X, non_finite, int(negative.sum())


def to_table(pa, row_id, y, X, features, dtype):
    cols = {"row_id": row_id.astype(np.int64), "y": y.astype(np.int8)}
    cols.update({c: X[:, j].astype(dtype) for j, c in enumerate(features)})
    return pa.table(cols)


def batches(pq, path, features):
    """Parquet dosyasını satır grupları halinde okur: row_id, y, X (dosyadaki tipte)."""
    with pq.ParquetFile(path) as pf:
        for g in range(pf.num_row_groups):
            t = pf.read_row_group(g)
            X = np.column_stack([t.column(c).to_numpy() for c in features])
            yield t.column("row_id").to_numpy(), t.column("y").to_numpy(), X


# ----------------------------------------------------------------------------- girdi kontrolleri
def check_config(cfg):
    pp, dec = cfg["preprocessing"], cfg["data_decisions"]
    expected = {"imputer": "median", "scaler": "standard", "class_weights": False, "resampling": False}
    wrong = {k: pp.get(k) for k, v in expected.items() if pp.get(k) != v}
    wrong.update({k: dec.get(k) for k, v in {"non_finite": "impute_train_median",
                                             "negative_iat": "treat_as_missing"}.items() if dec.get(k) != v})
    if wrong:
        sys.exit(f"[HATA] Bu betik yalnız onaylı kararları uygular; uyumsuz ayar: {wrong}")


def check_inputs(audit, split_man, ds):
    """CSV, audit ve split birbirine ait mi? Feature sırasını ve split dosyasının yolunu döner."""
    csv_path = ds["csv"]
    if split_man["audit_run_id"] != audit["run_id"] or split_man["partial"] != audit["partial_audit"]:
        sys.exit(f"[DUR] Split ({split_man['audit_run_id']}) bu audit'ten ({audit['run_id']}) üretilmemiş.")
    if not os.path.exists(csv_path):
        sys.exit(f"[HATA] CSV bulunamadı: {csv_path}")
    if os.path.getsize(csv_path) != audit["size_bytes"]:
        sys.exit("[DUR] CSV boyutu audit manifestinden farklı; dosya değişmiş olabilir.")
    if [c.strip() for c in pd.read_csv(csv_path, nrows=0).columns] != audit["columns"]:
        sys.exit("[DUR] CSV sütunları audit manifestinden farklı.")
    if not audit["partial_audit"] and sha256_file(csv_path) != audit["sha256"]:
        sys.exit("[DUR] CSV SHA-256 değeri audit manifestinden farklı.")

    features = audit["feature_order"]
    leaked = sorted(set(features) & {ds["label_col"], *(ds.get("excluded_cols") or [])})
    if leaked or IAT not in features:
        sys.exit(f"[DUR] Feature listesi hatalı. Etiket/dışlanan sütun: {leaked}; IAT var mı: {IAT in features}")

    assign = split_man["files"]["split_assignment"]
    if not os.path.exists(assign["path"]):
        sys.exit(f"[HATA] Dosya yok: {assign['path']}")
    if sha256_file(assign["path"]) != assign["sha256"]:
        sys.exit(f"[DUR] {assign['path']} SHA-256 değeri split manifestinden farklı.")
    return features, assign["path"]


def load_split_codes(path, split_man, n_rows):
    """CSV satır numarası -> set kodu (0=train, 1=val, 2=test, -1=dışlanan)."""
    df = pd.read_parquet(path, columns=["row_id", "split"])
    row_id = df["row_id"].to_numpy()
    if len(df) != split_man["n_rows_split"] or row_id.min() < 0 or row_id.max() >= n_rows:
        sys.exit("[DUR] split_assignment.parquet manifestle uyuşmuyor.")
    code = np.full(n_rows, -1, np.int8)
    code[row_id] = df["split"].astype(pd.CategoricalDtype(SPLITS)).cat.codes.to_numpy()
    if int((code < 0).sum()) != split_man["n_rows_excluded"]:
        sys.exit("[DUR] row_id benzersiz değil ya da dışlanan satır sayısı manifestten farklı.")
    return code


def expected_counts(split_dir, classes):
    """Aşama 04 tablosundan train/val için beklenen satır ve Inf/NaN'lı satır sayıları."""
    d = pd.read_csv(os.path.join(split_dir, "split_class_distribution.csv"))
    d = d[d["split"].isin(SETS)].set_index(["split", "class"])
    grid = lambda col: np.array([[int(d.loc[(s, c), col]) for c in classes] for s in SETS])
    return grid("n_rows"), grid("n_non_finite_rows")


# ----------------------------------------------------------------------------- ana akış
def main():
    ap = argparse.ArgumentParser(description="Aşama 05: median imputer + StandardScaler, yalnız train'de fit.")
    ap.add_argument("--config", default="configs/protocol.yaml")
    ap.add_argument("--audit-dir", default="results/audit_v2")
    ap.add_argument("--split-dir", default="results/04_split_v2", help="split_manifest.json klasörü.")
    ap.add_argument("--out", default=None, help="Varsayılan: results/05_preprocess_v2 (kesitte _sample).")
    ap.add_argument("--artifacts", default=None, help="Varsayılan: artifacts/preprocess_v2 (kesitte _sample).")
    ap.add_argument("--data-dir", default=None, help="Varsayılan: data/processed_v2 (kesitte _sample).")
    ap.add_argument("--chunksize", type=int, default=1_000_000)
    ap.add_argument("--allow-partial", action="store_true", help="Kesit audit/split üzerinde denemeye izin ver.")
    args = ap.parse_args()
    t0 = time.time()
    lap = lambda: f"({time.time() - t0:,.0f} s)"

    # ---------------- 1. Kontroller ----------------
    print("[1/6] Paket, ayar ve girdi kontrolleri...")
    missing = [p for p in ("pyarrow", "tabulate", "sklearn", "torch") if importlib.util.find_spec(p) is None]
    if missing:
        sys.exit(f"[HATA] Eksik paket: {missing}. Kurulum: requirements.txt")
    import pyarrow as pa
    import pyarrow.parquet as pq
    import sklearn
    import torch
    from sklearn.impute import SimpleImputer
    from sklearn.preprocessing import StandardScaler

    with open(args.config, "rb") as f:
        cfg_bytes = f.read()
    cfg = yaml.safe_load(cfg_bytes.decode("utf-8"))
    check_config(cfg)
    ds = cfg["dataset"]
    classes, k = list(ds["classes"]), len(ds["classes"])

    audit = read_json(os.path.join(args.audit_dir, "dataset_manifest.json"))
    split_man = read_json(os.path.join(args.split_dir, "split_manifest.json"))
    if audit["partial_audit"] != args.allow_partial:
        sys.exit("[DUR] --allow-partial yalnız ve mutlaka kesit denemesinde kullanılır "
                 f"(audit kesit mi: {audit['partial_audit']}).")
    defaults = {"out": "results/05_preprocess_v2", "artifacts": "artifacts/preprocess_v2", "data_dir": "data/processed_v2"}
    for name, base in defaults.items():
        if getattr(args, name) is None:
            setattr(args, name, base + ("_sample" if args.allow_partial else ""))
        elif args.allow_partial and os.path.normpath(getattr(args, name)) == os.path.normpath(base):
            sys.exit(f"[DUR] Kesit denemesi gerçek çıktı klasörüne yazamaz: {base}")
    manifest_path = os.path.join(args.out, "preprocess_manifest.json")
    if os.path.exists(manifest_path) and not args.allow_partial:
        sys.exit(f"[DUR] {manifest_path} zaten var; ön işleme nesneleri sabittir.")

    check_mapping(ds["label_mapping"], args.audit_dir)
    mapping = load_mapping(ds["label_mapping"], classes)
    label_code = {key: classes.index(c) for key, c in zip(mapping["key"], mapping["main_class"])}
    features, assign_path = check_inputs(audit, split_man, ds)
    iat, n_feat, n_rows = features.index(IAT), len(features), audit["n_rows"]
    want_rows, want_nonfin = expected_counts(args.split_dir, classes)

    tmp_dir = os.path.join("data", "interim", os.path.basename(os.path.normpath(args.out)))
    for d in (args.out, args.artifacts, args.data_dir, tmp_dir):
        os.makedirs(d, exist_ok=True)
    free_gb = shutil.disk_usage(tmp_dir).free / 1e9
    if not args.allow_partial and free_gb < MIN_FREE_GB:
        sys.exit(f"[DUR] Boş disk alanı {free_gb:.0f} GB; en az {MIN_FREE_GB} GB gerekli.")
    raw_path = {s: os.path.join(tmp_dir, f"{s}_raw.parquet") for s in SETS}
    final_path = {s: os.path.join(args.data_dir, f"{s}.parquet") for s in SETS}
    out = lambda name: os.path.join(args.out, name)
    art = lambda name: os.path.join(args.artifacts, name)
    code = load_split_codes(assign_path, split_man, n_rows)
    print(f"      tamam; {n_feat} feature, {k} sınıf {lap()}")

    # ---------------- 2. CSV -> train/val (float64, geçici) ----------------
    print("[2/6] CSV okunuyor; train ve validation ayrılıyor, test satırları atılıyor...")
    n_cls, n_nonfin = np.zeros((2, k), np.int64), np.zeros((2, k), np.int64)
    n_missing, n_neg_iat = np.zeros((2, n_feat), np.int64), [0, 0]
    writers = {}
    start = 0
    reader = pd.read_csv(ds["csv"], header=0, names=audit["columns"], usecols=[*features, ds["label_col"]],
                         dtype={ds["label_col"]: "string"}, chunksize=args.chunksize,
                         nrows=audit["nrows_limit"], low_memory=False)
    for ci, ch in enumerate(reader):
        end = start + len(ch)
        if end > n_rows:
            sys.exit(f"[DUR] CSV'de audit'tekinden ({n_rows:,}) fazla satır var.")
        c = code[start:end]
        keep = (c == 0) | (c == 1)
        ch, c, row_id = ch.loc[keep], c[keep], np.arange(start, end)[keep]   # test bu satırda atılır
        start = end

        lab = norm_label(ch[ds["label_col"]])
        y = lab.map(label_code)
        if y.isna().any():
            sys.exit(f"[DUR] Bilinmeyen ya da boş etiket: {sorted(lab[y.isna()].fillna('<boş>').unique())}")
        y = y.astype("int8").to_numpy()
        X = ch[features].to_numpy(dtype="float64", na_value=np.nan)
        del ch
        for s, name in enumerate(SETS):
            m = c == s
            if not m.any():
                continue
            Xs, bad, neg = clean(X[m], iat)
            n_cls[s] += np.bincount(y[m], minlength=k)
            n_nonfin[s] += np.bincount(y[m][bad], minlength=k)
            n_missing[s] += np.isnan(Xs).sum(0)
            n_neg_iat[s] += neg
            table = to_table(pa, row_id[m], y[m], Xs, features, np.float64)
            if name not in writers:
                writers[name] = pq.ParquetWriter(raw_path[name], table.schema)
            writers[name].write_table(table, row_group_size=len(table))
        print(f"      chunk {ci + 1}: {end:,} satır {lap()}")
    for w in writers.values():
        w.close()
    if start != n_rows:
        sys.exit(f"[DUR] CSV'den {start:,} satır okundu, audit'te {n_rows:,}.")
    if not np.array_equal(n_cls, want_rows) or not np.array_equal(n_nonfin, want_nonfin):
        sys.exit(f"[DUR] Sayılar Aşama 04 tablosundan farklı.\nSatır: {n_cls.tolist()} / {want_rows.tolist()}\n"
                 f"Inf/NaN: {n_nonfin.tolist()} / {want_nonfin.tolist()}")
    del code
    n_train, n_val = (int(v) for v in n_cls.sum(1))
    print(f"      train {n_train:,} | val {n_val:,}; sayılar Aşama 04 ile aynı")

    # ---------------- 3. Yalnız train üzerinde fit ----------------
    print("[3/6] Median ve StandardScaler yalnız train üzerinde fit ediliyor...")
    median, mean, var = (np.empty(n_feat) for _ in range(3))
    constant = []
    for j, name in enumerate(features):
        col = pq.read_table(raw_path["train"], columns=[name]).column(0).to_numpy().copy()
        nan = np.isnan(col)
        if nan.all():
            sys.exit(f"[DUR] {name} train'de tamamen boş.")
        median[j] = np.median(col[~nan])
        col[nan] = median[j]
        mean[j], var[j] = col.mean(), col.var()
        if col.min() == col.max():
            constant.append(name)
    if constant:
        print(f"[UYARI] Train'de sabit feature: {constant}")

    # SimpleImputer parça parça fit edilemez ve 31 milyon satır belleğe sığmaz. Tek satırlık median matrisiyle
    # fit edilince statistics_ tam olarak yukarıdaki train median'larıdır.
    imputer = SimpleImputer(strategy="median").fit(median.reshape(1, -1))
    scaler = StandardScaler()
    for _, _, X in batches(pq, raw_path["train"], features):
        scaler.partial_fit(imputer.transform(X))
    if not np.array_equal(imputer.statistics_, median) or int(np.max(scaler.n_samples_seen_)) != n_train:
        sys.exit("[DUR] İç kontrol: imputer median'ları ya da scaler'ın gördüğü satır sayısı yanlış.")
    if not (np.allclose(scaler.mean_, mean, rtol=1e-6, atol=1e-9)
            and np.allclose(scaler.var_, var, rtol=1e-6, atol=1e-9)):
        sys.exit("[DUR] İç kontrol: scaler ortalama/varyansı doğrudan hesaptan farklı.")
    print(f"      tamam {lap()}")

    # ---------------- 4. Nesneleri kaydet ----------------
    print("[4/6] Nesneler kaydediliyor...")
    for name, obj in (("imputer.pkl", imputer), ("scaler.pkl", scaler)):
        with open(art(name), "wb") as f:
            pickle.dump(obj, f)
    with open(art("imputer.pkl"), "rb") as f:
        imputer = pickle.load(f)                  # bundan sonra diskteki nesneler kullanılır
    with open(art("scaler.pkl"), "rb") as f:
        scaler2 = pickle.load(f)
    if not (np.array_equal(imputer.statistics_, median) and np.array_equal(scaler2.mean_, scaler.mean_)
            and np.array_equal(scaler2.scale_, scaler.scale_)):
        sys.exit("[DUR] İç kontrol: geri yüklenen nesneler farklı.")
    scaler = scaler2
    params = {"features": features, "median": median.tolist(), "mean": scaler.mean_.tolist(),
              "scale": scaler.scale_.tolist()}
    write_json(params, art("preprocess_params.json"))
    write_json(features, art("feature_order.json"))
    write_json({"classes": classes, "class_to_code": {c: i for i, c in enumerate(classes)},
                "source": "configs/protocol.yaml -> dataset.classes"}, art("label_encoder.json"))

    # ---------------- 5. Dönüştür ----------------
    print("[5/6] Train ve validation dönüştürülüyor (yalnız transform)...")
    for name in SETS:
        writer = None
        for row_id, y, X in batches(pq, raw_path[name], features):
            table = to_table(pa, row_id, y, scaler.transform(imputer.transform(X)), features, np.float32)
            writer = writer or pq.ParquetWriter(final_path[name], table.schema)
            writer.write_table(table, row_group_size=len(table))
        writer.close()
        print(f"      {name}: yazıldı {lap()}")

    # ---------------- 6. Yazılan dosyaları doğrula, raporla ----------------
    print("[6/6] Yazılan dosyalar geri okunup doğrulanıyor...")
    z_mean, z_std, z_max = (np.zeros((2, n_feat)) for _ in range(3))
    shapes = {}
    for s, name in enumerate(SETS):
        counts, total, square = np.zeros(k, np.int64), np.zeros(n_feat), np.zeros(n_feat)
        last_id = -1
        for row_id, y, X in batches(pq, final_path[name], features):
            if X.dtype != np.float32 or not np.isfinite(X).all():
                sys.exit(f"[DUR] {name}: float32 olmayan ya da NaN/Inf içeren değer var.")
            if y.min() < 0 or y.max() >= k or row_id[0] <= last_id or (np.diff(row_id) <= 0).any():
                sys.exit(f"[DUR] {name}: etiket kodu aralık dışında ya da row_id sıralı/benzersiz değil.")
            last_id = row_id[-1]
            if name not in shapes:
                tx, ty = torch.from_numpy(X[:256].copy()), torch.from_numpy(y[:256].astype(np.int64))
                shapes[name] = {"DNN": list(tx.shape), "CNN/LSTM/GRU": list(tx.unsqueeze(-1).shape),
                                "y": list(ty.shape), "X_dtype": str(tx.dtype), "y_dtype": str(ty.dtype)}
            counts += np.bincount(y, minlength=k)
            X = X.astype(np.float64)
            total += X.sum(0)
            square += (X ** 2).sum(0)
            z_max[s] = np.maximum(z_max[s], np.abs(X).max(0))
        if not np.array_equal(counts, want_rows[s]):
            sys.exit(f"[DUR] {name}: yazılan sınıf sayıları Aşama 04'ten farklı: {counts.tolist()}")
        n = counts.sum()
        z_mean[s] = total / n
        z_std[s] = np.sqrt(np.maximum(square / n - z_mean[s] ** 2, 0))
        batch = min(256, shapes[name]["y"][0])
        if shapes[name]["DNN"] != [batch, n_feat] or shapes[name]["CNN/LSTM/GRU"] != [batch, n_feat, 1]:
            sys.exit(f"[DUR] {name}: tensor şekli beklenenden farklı: {shapes[name]}")
    varies = np.array([c not in constant for c in features])
    if np.abs(z_mean[0]).max() > TOL or np.abs(z_std[0][varies] - 1).max() > TOL:
        sys.exit("[DUR] Ölçeklenmiş train'in ortalaması 0 ya da standart sapması 1 değil.")

    stats = pd.DataFrame({
        "feature": features, "train_median": median, "train_mean": scaler.mean_, "train_scale": scaler.scale_,
        "n_imputed_train": n_missing[0], "n_imputed_val": n_missing[1],
        "val_mean_scaled": z_mean[1].round(4), "val_std_scaled": z_std[1].round(4),
        "max_abs_scaled_train": z_max[0].round(2), "max_abs_scaled_val": z_max[1].round(2)})
    stats.to_csv(out("feature_stats.csv"), index=False)
    counts_df = pd.DataFrame([{"split": name, "class": c, "code": i, "n_rows": int(n_cls[s, i]),
                               "pct_within_split": round(n_cls[s, i] / n_cls[s].sum() * 100, 4),
                               "n_non_finite_rows": int(n_nonfin[s, i])}
                              for s, name in enumerate(SETS) for i, c in enumerate(classes)])
    counts_df.to_csv(out("class_counts.csv"), index=False)

    now = datetime.now(timezone.utc)
    files = {**{n: art(n) for n in ("imputer.pkl", "scaler.pkl", "preprocess_params.json",
                                    "label_encoder.json", "feature_order.json")},
             **{f"{s}.parquet": final_path[s] for s in SETS}}
    manifest = {
        "run_id": now.strftime("preprocess_%Y%m%dT%H%M%SZ"),
        "created_at_utc": now.isoformat(timespec="seconds"),
        "git_commit": git("rev-parse", "HEAD"),
        "git_dirty_tracked": bool(git("status", "--porcelain", "--untracked-files=no")),
        "config": args.config, "config_sha256": hashlib.sha256(cfg_bytes).hexdigest(),
        "mapping_sha256": sha256_file(ds["label_mapping"]),
        "partial": audit["partial_audit"],
        "audit_run_id": audit["run_id"], "split_run_id": split_man["run_id"],
        "split_hash": split_man["split_hash"], "split_seed": split_man["seed"],
        "source_csv_sha256": audit["sha256"],
        "imputer": "median", "scaler": "standard", "feature_selection": None,
        "class_weights": False, "resampling": False,
        "fit_on": "train", "n_rows_fit": n_train, "n_rows": {"train": n_train, "val": n_val},
        "n_features": n_feat, "constant_features_train": constant,
        "n_negative_iat": dict(zip(SETS, n_neg_iat)),
        "n_non_finite_rows": {name: int(n_nonfin[s].sum()) for s, name in enumerate(SETS)},
        "test_transformed": False, "test_labels_used": False,
        "tensor_shapes_batch256": shapes,
        "params_sha256": hashlib.sha256(json.dumps(params).encode("utf-8")).hexdigest(),
        "files": {key: {"path": p.replace("\\", "/"), "sha256": sha256_file(p)} for key, p in files.items()},
        "hardware": hardware(),
        "versions": {"python": platform.python_version(), "numpy": np.__version__, "pandas": pd.__version__,
                     "pyarrow": pa.__version__, "scikit-learn": sklearn.__version__, "torch": torch.__version__},
        "elapsed_s": round(time.time() - t0, 1),
    }
    md = lambda d: d.to_markdown(index=False)
    lines = [
        "# Ön işleme raporu (Aşama 05)" + (" — KESİT DENEMESİ, gerçek nesneler değil" if manifest["partial"] else ""),
        "",
        f"- Run ID: `{manifest['run_id']}` | Git commit: `{manifest['git_commit']}` | "
        f"Commit edilmemiş değişiklik: {'VAR' if manifest['git_dirty_tracked'] else 'yok'}",
        f"- Audit: `{audit['run_id']}` | Split: `{split_man['run_id']}` | Split hash: `{split_man['split_hash']}`",
        f"- Fit: yalnız train, {n_train:,} satır | Validation: {n_val:,} satır, yalnız transform",
        "- Test dönüştürülmedi; test etiketleri kullanılmadı",
        f"- Feature: {n_feat} | Train'de sabit feature: {constant or 'yok'}",
        f"- Inf/NaN'lı satır: train {manifest['n_non_finite_rows']['train']}, val "
        f"{manifest['n_non_finite_rows']['val']} | Negatif IAT: train {n_neg_iat[0]}, val {n_neg_iat[1]}",
        "- Sınıf ağırlığı, yeniden örnekleme ve feature selection yok",
        f"- Parametre SHA-256: `{manifest['params_sha256']}`",
        f"- Süre: {manifest['elapsed_s']:,} s", "",
        "## Sınıf sayıları (Aşama 04 ile aynı)", "", md(counts_df), "",
        "## Tensor şekilleri (256 satırlık örnek)", "",
        md(pd.DataFrame([{"split": s, **{a: str(b) for a, b in v.items()}} for s, v in shapes.items()])), "",
        "(N,F,1) girdide F zaman adımı değildir; CNN, LSTM ve GRU feature-axis baseline'dır.", "",
        "## Feature istatistikleri", "", md(stats), "",
        "Ölçekleme yalnız train ortalaması ve sapmasıyla yapıldığı için validation ortalaması tam 0, sapması tam 1 "
        "olmaz. max_abs_scaled büyükse feature'da uç değer vardır; değerler kırpılmadı.",
    ]
    with open(out("preprocess_report.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    for p in raw_path.values():                   # yalnız bu betiğin yazdığı geçici dosyalar
        try:
            os.remove(p)
        except OSError as e:
            print(f"[UYARI] Geçici dosya silinemedi, elle silebilirsin: {p} ({e})")
    # Manifest en son yazılır: varlığı koşunun eksiksiz tamamlandığını gösterir
    write_json(manifest, manifest_path)
    print(f"[OK] Rapor: {out('preprocess_report.md')} | süre {manifest['elapsed_s']:,} s")


if __name__ == "__main__":
    main()
