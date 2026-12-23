"""
Aşama 03 (veri sürümü v2) - Çoğunluk sınıflarını split'ten ÖNCE azaltma

DDoS, DoS ve Mirai, configs/protocol.yaml -> data_reduction.max_rows değerine indirilir. Diğer bütün satırlar
(etiketi boş olanlar dahil) aynen kalır. Danışman onaylı protokol sapmasıdır: docs/deviation_log.csv.

Girdi : ham CSV (yalnız okunur) ve v1 denetiminin manifesti ile alt tür tablosu (results/audit/).
Ayar  : configs/protocol.yaml -> data_reduction, dataset.

Kullanım:
    # 1) 100k kesit denemesi (sınıf sınırı sample_max_rows; çıktılar *_sample klasörlerine gider)
    python src/reduce_data.py --allow-partial
    # 2) Tam veri
    python src/reduce_data.py

Yöntem:
  1. CSV'nin yalnız etiket sütunu okunur; alt tür sayıları v1 denetimiyle aynı olmalıdır.
  2. Azaltılan her sınıfta satırlar sabit seed ile, tekrarsız ve rastgele seçilir. Alt türlerin sınıf içi oranı
     korunur (en büyük kalan yöntemi; her alt türden en az bir satır).
  3. Seçilen satırlar ham CSV'den bayt bayt kopyalanır: sayılar yeniden biçimlenmez, satır sırası değişmez.
  4. Yeni dosyanın etiketleri geri okunur; seçilen satırların etiket dizisiyle birebir aynı olmalıdır.
Biri sağlanmazsa betik DURUR; tamamlanmamış dosya gerçek adını almaz.

Ham CSV DEĞİŞTİRİLMEZ. Eski split'in test etiketleri (data/splits/private/) OKUNMAZ. Etiketler split'ten önce, yalnız
seçim için ham CSV'den okunur; yeni split bu dosyadan sonra yapılır.

Çıktılar:
  dataset.csv (data/reduced/, Git dışında)   ham CSV ile aynı sütunlar
  data/reduced/source_rows.parquet           row_id (yeni dosya) -> source_row_id (ham CSV)
  results/03_reduction_v2/                   reduction_table.csv, reduction_report.md, reduction_manifest.json
"""
import argparse
import hashlib
import importlib.util
import os
import platform
import shutil
import sys
import time
from datetime import datetime, timezone

import numpy as np
import pandas as pd
import yaml

from data_audit import load_mapping, norm_label
from preprocess import read_json, write_json
from smoke_test import stratified_indices
from split_data import check_mapping, git, hardware, sha256_file

MIN_FREE_GB = 5


def read_labels(path, columns, label_col, code_of, chunksize, nrows):
    """Yalnız etiket sütunu: satır başına alt tür kodu (boş etiket -1)."""
    codes = []
    for ch in pd.read_csv(path, header=0, names=columns, usecols=[label_col], dtype={label_col: "string"},
                          chunksize=chunksize, nrows=nrows):
        lab = norm_label(ch[label_col])
        unknown = sorted(set(lab.dropna().unique()) - set(code_of))
        if unknown:
            sys.exit(f"[DUR] Eşlenemeyen etiket: {unknown}")
        codes.append(lab.map(code_of).fillna(-1).astype("int16").to_numpy())
    return np.concatenate(codes)


def select_rows(sub, cls, caps, classes, rng):
    """Tutulacak satırlar. caps'te olmayan sınıflar ve boş etiketli satırlar aynen kalır."""
    keep = np.ones(len(sub), bool)
    for c, name in enumerate(classes):
        if name not in caps:
            continue
        idx = np.flatnonzero(cls == c)
        if len(idx) <= caps[name]:
            sys.exit(f"[DUR] {name}: {len(idx):,} satır var, sınır {caps[name]:,}; azaltma gerekmiyor. Ayarı kontrol et.")
        subtypes, local = np.unique(sub[idx], return_inverse=True)
        chosen = stratified_indices(local, caps[name], len(subtypes), rng)
        if len(chosen) != caps[name]:
            sys.exit(f"[DUR] İç kontrol: {name} için {len(chosen):,} satır seçildi, {caps[name]:,} olmalıydı.")
        keep[idx] = False
        keep[idx[chosen]] = True
    return keep


def copy_rows(source, target, keep, whole_file):
    """Başlığı ve seçilen satırları bayt bayt kopyalar."""
    lines = written = 0
    with open(source, "rb") as fi, open(target, "wb") as fo:
        fo.write(fi.readline())
        for flag, line in zip(keep.tobytes(), fi):      # bool dizisi: satır başına bir bayt (0 ya da 1)
            lines += 1
            if flag:
                fo.write(line)
                written += 1
        rest = fi.read(1024).strip()
    if lines != len(keep) or written != int(keep.sum()):
        sys.exit(f"[DUR] CSV'de {lines:,} satır okundu, {len(keep):,} bekleniyordu.")
    if whole_file and rest:
        sys.exit("[DUR] CSV'de denetimdekinden fazla satır var.")


def main():
    ap = argparse.ArgumentParser(description="Veri sürümü v2: DDoS, DoS ve Mirai'yi split'ten önce azaltır.")
    ap.add_argument("--config", default="configs/protocol.yaml")
    ap.add_argument("--chunksize", type=int, default=1_000_000)
    ap.add_argument("--allow-partial", action="store_true", help="Ham CSV'nin ilk 100 bin satırında dene.")
    args = ap.parse_args()
    t0 = time.time()
    lap = lambda: f"({time.time() - t0:,.0f} s)"

    # ---------------- 1. Kontroller ----------------
    print("[1/5] Ayar ve girdi kontrolleri (ham CSV'nin SHA-256 değeri dahil)...")
    missing = [p for p in ("pyarrow", "tabulate", "sklearn", "torch") if importlib.util.find_spec(p) is None]
    if missing:
        sys.exit(f"[HATA] Eksik paket: {missing}. Komutu .venv\\Scripts\\python ile çalıştır.")
    with open(args.config, "rb") as f:
        cfg_bytes = f.read()
    cfg = yaml.safe_load(cfg_bytes.decode("utf-8"))
    ds, rd = cfg["dataset"], cfg["data_reduction"]
    classes, label_col, source = list(ds["classes"]), ds["label_col"], rd["source_csv"]
    suffix = "_sample" if args.allow_partial else ""
    folder, file_name = os.path.split(ds["csv"])
    target = os.path.join(folder + suffix, file_name)
    rows_path = os.path.join(folder + suffix, "source_rows.parquet")
    out_dir = "results/03_reduction_v2" + suffix
    out = lambda name: os.path.join(out_dir, name)
    caps = {c: int(n) for c, n in rd["max_rows"].items()}
    if args.allow_partial:
        caps = {c: int(rd["sample_max_rows"]) for c in caps}
    if set(caps) - set(classes) or min(caps.values()) < 1:
        sys.exit(f"[HATA] data_reduction.max_rows geçersiz: {caps}")
    if os.path.abspath(target) == os.path.abspath(source):
        sys.exit("[DUR] Çıktı ham CSV'nin üzerine yazamaz.")
    if not args.allow_partial and (os.path.exists(target) or os.path.exists(out("reduction_manifest.json"))):
        sys.exit(f"[DUR] {target} ya da manifesti zaten var; v2 verisi sabittir.")

    audit_dir = rd["source_audit_dir"] + ("_sample100k" if args.allow_partial else "")
    audit = read_json(os.path.join(audit_dir, "dataset_manifest.json"))
    if audit["partial_audit"] != args.allow_partial:
        sys.exit(f"[DUR] {audit_dir} beklenen denetim değil (kesit mi: {audit['partial_audit']}).")
    if not os.path.exists(source):
        sys.exit(f"[HATA] CSV bulunamadı: {source}")
    if os.path.getsize(source) != audit["size_bytes"]:
        sys.exit("[DUR] Ham CSV'nin boyutu denetim manifestinden farklı.")
    source_sha = sha256_file(source)
    if audit["sha256"] and source_sha != audit["sha256"]:
        sys.exit("[DUR] Ham CSV'nin SHA-256 değeri denetim manifestinden farklı.")
    check_mapping(ds["label_mapping"], audit_dir)
    mapping = load_mapping(ds["label_mapping"], classes)
    for d in (folder + suffix, out_dir):
        os.makedirs(d, exist_ok=True)
    if shutil.disk_usage(folder + suffix).free / 1e9 < MIN_FREE_GB:
        sys.exit(f"[DUR] En az {MIN_FREE_GB} GB boş disk alanı gerekli.")
    print(f"      tamam {lap()}")

    # ---------------- 2. Etiketler ----------------
    print("[2/5] Etiket sütunu okunuyor...")
    names = mapping["key"].tolist()
    code_of = {name: i for i, name in enumerate(names)}
    class_of_sub = np.array([classes.index(c) for c in mapping["main_class"]] + [-1])       # son öğe: boş etiket (-1)
    sub = read_labels(source, audit["columns"], label_col, code_of, args.chunksize, audit["nrows_limit"])
    counts = np.bincount(sub[sub >= 0], minlength=len(names))
    v1 = pd.read_csv(os.path.join(audit_dir, "subtype_table.csv")).set_index("raw_label")["raw_n"]
    diff = {n: (int(counts[i]), int(v1.get(n, 0))) for i, n in enumerate(names) if counts[i] != v1.get(n, 0)}
    if len(sub) != audit["n_rows"] or int((sub < 0).sum()) != audit["empty_label_rows"] or diff:
        sys.exit(f"[DUR] Satır ya da alt tür sayıları v1 denetiminden farklı: {len(sub):,} satır, {diff}")
    cls = class_of_sub[sub].astype(np.int8)
    print(f"      {len(sub):,} satır; alt tür sayıları v1 denetimiyle aynı {lap()}")

    # ---------------- 3. Seçim ----------------
    print("[3/5] Satırlar seçiliyor...")
    keep = select_rows(sub, cls, caps, classes, np.random.default_rng(rd["seed"]))
    source_rows = np.flatnonzero(keep)
    kept = np.bincount(sub[keep & (sub >= 0)], minlength=len(names))
    untouched = np.array([classes[class_of_sub[i]] not in caps for i in range(len(names))])
    if not np.array_equal(kept[untouched], counts[untouched]):
        sys.exit("[DUR] İç kontrol: azaltılmaması gereken bir alt tür değişti.")
    print(f"      {len(source_rows):,} satır seçildi {lap()}")

    # ---------------- 4. Kopyala ve doğrula ----------------
    print("[4/5] Satırlar kopyalanıyor ve geri okunuyor...")
    tmp = target + ".tmp"
    copy_rows(source, tmp, keep, whole_file=not args.allow_partial)
    if [c.strip() for c in pd.read_csv(tmp, nrows=0).columns] != audit["columns"]:
        sys.exit("[DUR] Yeni dosyanın sütunları ham CSV'den farklı.")
    if not np.array_equal(read_labels(tmp, audit["columns"], label_col, code_of, args.chunksize, None), sub[keep]):
        sys.exit("[DUR] Yeni dosyanın etiket dizisi seçilen satırlardan farklı.")
    pd.DataFrame({"row_id": np.arange(len(source_rows)), "source_row_id": source_rows}).to_parquet(rows_path, index=False)
    os.replace(tmp, target)
    print(f"      tamam {lap()}")

    # ---------------- 5. Rapor ----------------
    print("[5/5] Rapor...")
    table = pd.DataFrame([{
        "class": classes[class_of_sub[i]], "subtype": n, "source_n": int(counts[i]), "kept_n": int(kept[i]),
        "kept_pct": round(kept[i] / counts[i] * 100, 4) if counts[i] else 0.0} for i, n in enumerate(names)])
    in_class = lambda col: (table[col] / table.groupby("class")[col].transform("sum") * 100).round(4)
    table["source_pct_in_class"], table["kept_pct_in_class"] = in_class("source_n"), in_class("kept_n")
    table["order"] = table["class"].map(classes.index)
    table = table.sort_values(["order", "source_n"], ascending=[True, False]).drop(columns="order")
    table.to_csv(out("reduction_table.csv"), index=False)
    by_class = table.groupby("class")[["source_n", "kept_n"]].sum().reindex(classes).reset_index()
    for col in ("source", "kept"):
        by_class[f"{col}_pct_of_data"] = (by_class[f"{col}_n"] / by_class[f"{col}_n"].sum() * 100).round(4)

    now = datetime.now(timezone.utc)
    manifest = {
        "run_id": now.strftime("reduce_%Y%m%dT%H%M%SZ"), "created_at_utc": now.isoformat(timespec="seconds"),
        "dataset_version": ds["version"], "git_commit": git("rev-parse", "HEAD"),
        "git_dirty_tracked": bool(git("status", "--porcelain", "--untracked-files=no")),
        "config": args.config, "config_sha256": hashlib.sha256(cfg_bytes).hexdigest(),
        "mapping_sha256": sha256_file(ds["label_mapping"]), "partial": args.allow_partial,
        "source_csv": os.path.basename(source), "source_csv_sha256": source_sha, "source_audit_run_id": audit["run_id"],
        "method": "sınıf içinde alt tür oranları korunan, tekrarsız rastgele satır seçimi; split'ten önce",
        "seed": rd["seed"], "max_rows": caps, "n_rows_source": len(sub), "n_rows_kept": len(source_rows),
        "empty_label_rows_kept": int((sub[keep] < 0).sum()),
        "source_rows_sha256": hashlib.sha256(source_rows.astype("<i8").tobytes()).hexdigest(),
        "old_test_labels_read": False,
        "files": {k: {"path": p.replace("\\", "/"), "sha256": sha256_file(p)}
                  for k, p in {"csv": target, "source_rows": rows_path}.items()},
        "hardware": hardware(), "versions": {"python": platform.python_version(), "numpy": np.__version__,
                                             "pandas": pd.__version__},
        "elapsed_s": round(time.time() - t0, 1)}
    md = lambda d: d.to_markdown(index=False)
    lines = [
        "# Veri azaltma raporu (veri sürümü v2)" + (" — KESİT DENEMESİ" if args.allow_partial else ""), "",
        f"- Run ID: `{manifest['run_id']}` | Git commit: `{manifest['git_commit']}` | "
        f"Commit edilmemiş değişiklik: {'VAR' if manifest['git_dirty_tracked'] else 'yok'}",
        f"- Kaynak: `{manifest['source_csv']}` | SHA-256: `{source_sha}` | Denetim: `{audit['run_id']}`",
        f"- Yeni dosya: `{manifest['files']['csv']['path']}` | SHA-256: `{manifest['files']['csv']['sha256']}`",
        f"- Seed: {rd['seed']} | Sınırlar: {caps}",
        f"- Satır: {len(sub):,} → {len(source_rows):,} (etiketi boş {manifest['empty_label_rows_kept']} satır dahil)",
        f"- Süre: {manifest['elapsed_s']:,} s", "",
        "Bütün kontroller geçti: kaynak sayıları v1 denetimiyle aynı, diğer sınıflar değişmedi, yeni dosyanın etiket "
        "dizisi seçilen satırlarla aynı.", "",
        "## Ana sınıflar", "", md(by_class), "", "## Alt türler", "", md(table), "",
        "Azaltma split'ten önce yapıldığı için validation ve test dağılımı da değişir (docs/limitations.md L11).",
    ]
    with open(out("reduction_report.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    # En son yazılır: varlığı azaltmanın eksiksiz tamamlandığını gösterir
    write_json(manifest, out("reduction_manifest.json"))
    print(f"[OK] Rapor: {out('reduction_report.md')} | süre {manifest['elapsed_s']:,} s")


if __name__ == "__main__":
    main()
