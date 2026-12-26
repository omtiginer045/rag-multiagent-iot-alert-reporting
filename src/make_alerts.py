"""
Aşama 10 - alert batch'inin üretilmesi (protokol Bölüm 10)

Kural: results/10_alerts/selection_rule.md. Test açılmadan önce yazıldı ve danışman onayladı; bu betik onu uygular.
  1. Yedi saldırı ailesinin her birinden, gerçek sınıfa göre rastgele bir kayıt seçilir (seed: alerts.seed).
     Tahmine bakılmaz; yanlış sınıflandırılan kayıt da değiştirilmez.
  2. Kayıtların sırası aynı üreteçle karıştırılır; kimlikler bu sıraya göre verilir.
  3. Tahmin ve olasılıklar Aşama 09'un dosyasından alınır; model çalıştırılmaz.
  4. Alert'te 39 feature ham değerleriyle bulunur. Gerçek sınıf, alt tür ve satır numarası yalnız gold dosyasına yazılır.

Kullanım:
    python src/make_alerts.py --pilot      # validation: prompt, RAG ve rubrik denemeleri için P0001-P0007
    python src/make_alerts.py              # test: final alert'ler A0001-A0007

Final alert'ler için koşullar: test değerlendirmesi tamamlanmış, seçim kuralı test koşusundan beri değişmemiş, betik ve
şema commit edilmiş olmalı. Batch bir kez üretilir. Betik yeniden çalıştırılırsa dosyalara dokunmaz, yalnız aynı sonucu
verip vermediğini denetler.

Çıktılar:
    results/10_alerts/[pilot_]alerts_batch.json      ajanlara gidecek tek dosya
    results/10_alerts/[pilot_]alert_manifest.json    SHA-256 değerleri ve koşu bilgisi
    data/gold/gold[_pilot].csv                       PRIVATE, Git dışında; ajanlara ve AI asistanına verilmez
"""
import argparse
import csv
import hashlib
import importlib.util
import io
import json
import os
import sys
import time
from datetime import datetime, timezone

import numpy as np
import pandas as pd
import yaml

import preprocess
from near_duplicate import check_round_sig, hash_pair, round_sig
from preprocess import load_split_codes, read_json, write_json
from split_data import SPLITS, git, hardware, sha256_file

BENIGN = "Benign"
OUT_DIR = "results/10_alerts"
GOLD_DIR = "data/gold"
RULE = f"{OUT_DIR}/selection_rule.md"
SCHEMA = f"{OUT_DIR}/alert_schema.json"
TEST_RUNS = "results/09_ids/test_runs.json"
LIMITATIONS = [
    "asset identity, product and version are unavailable",
    "no address, timestamp or session information; any relation between alerts is unknown",
    "probabilities are uncalibrated softmax scores",
    "feature values are raw dataset values; units are not stated in the source file",
]


def check_final(evaluation):
    """Final alert koşulları. Eksik varsa hepsini yazar ve durur."""
    problems = []
    done = [r for r in read_json(TEST_RUNS) if r["finished"]]
    if [r["run_id"] for r in done] != [evaluation["run_id"]] or not evaluation["test_read"]:
        problems.append("tamamlanmış tek bir test değerlendirmesi yok ya da manifesti farklı")
    # Git nesne kimlikleri karşılaştırılır; satır sonu farkından etkilenmez
    before, today = git("rev-parse", f"{evaluation['git_commit']}:{RULE}"), git("hash-object", RULE)
    if not before or before != today:
        problems.append(f"{RULE} test koşusundan sonra değişmiş")
    if git("status", "--porcelain", "--untracked-files=no") != "":
        problems.append("commit edilmemiş değişiklik var ya da Git çalışmıyor")
    problems += [f"commit edilmemiş dosya: {p}" for p in ("src/make_alerts.py", SCHEMA) if not git("ls-files", p)]
    if problems:
        sys.exit("[DUR] Final alert'ler üretilmedi. Eksik koşullar:\n  - " + "\n  - ".join(problems))


def select_rows(row_id, y, classes, seed):
    """Seçim kuralı madde 1-5. Döner: kimlik sırasına göre satır numaraları."""
    rng, chosen = np.random.default_rng(seed), []
    for i, name in enumerate(classes):
        if name == BENIGN:
            continue
        candidates = np.sort(row_id[y == i])
        if len(candidates) == 0:
            sys.exit(f"[DUR] {name} ailesinde kayıt yok.")
        chosen.append(int(candidates[rng.integers(len(candidates))]))
    return [chosen[i] for i in rng.permutation(len(chosen))]


def scan_features(ds, audit, code, features, rows, digits, chunksize):
    """CSV'nin yalnız feature sütunlarını okur. Döner: satır -> ham değerler, satır -> train'de near-duplicate eşi var mı."""
    def hashes(X):                                   # evaluate_ids.py ve near_duplicate.py ile aynı kural
        raw = np.where(np.isfinite(X), X, np.nan) + 0.0
        return np.column_stack(hash_pair(np.column_stack([round_sig(raw[:, j], digits) for j in range(raw.shape[1])])))

    start, values, train = 0, {}, []
    for ch in pd.read_csv(ds["csv"], header=0, names=audit["columns"], usecols=features, chunksize=chunksize, low_memory=False):
        X, c = ch[features].to_numpy(dtype="float64", na_value=np.nan), code[start:start + len(ch)]
        if len(c) != len(ch):
            sys.exit("[DUR] CSV'de audit'tekinden fazla satır var.")
        values.update({r: X[r - start].copy() for r in rows if start <= r < start + len(ch)})
        train.append(hashes(X[c == 0]))
        start += len(ch)
    if start != len(code):
        sys.exit(f"[DUR] CSV'den {start:,} satır okundu, audit'te {len(code):,}.")
    train = np.concatenate(train)
    own = hashes(np.stack([values[r] for r in rows]))
    return values, {r: bool((train == h).all(axis=1).any()) for r, h in zip(rows, own)}


def read_lines(path, rows, columns):
    """Yalnız seçilen satırları metin olarak okur; değerler CSV'de yazıldığı gibi kalır. Diğer satırların etiketi okunmaz."""
    wanted, found = {r + 1: r for r in rows}, {}     # 0. satır başlık
    with open(path, encoding="utf-8-sig") as f:
        for i, line in enumerate(f):
            if i in wanted:
                cells = next(csv.reader([line]))
                if len(cells) != len(columns):
                    sys.exit("[DUR] Seçilen satırın sütun sayısı başlıktan farklı.")
                found[wanted[i]] = dict(zip(columns, cells))
                if len(found) == len(rows):
                    return found
    sys.exit("[DUR] Seçilen satırlardan bazıları CSV'de bulunamadı.")


def to_number(text):
    """CSV metni -> JSON sayısı. Boş, NaN ya da sonsuz değer None olur."""
    value = float(text) if text.strip() else np.nan
    if not np.isfinite(value):
        return None
    return int(value) if value.is_integer() else value


def build_alert(alert_id, cells, prediction, features, classes, model_id):
    predicted = classes[int(prediction["y_pred"])]
    values = {f: to_number(cells[f]) for f in features}
    empty = [f for f, v in values.items() if v is None]
    limitations = LIMITATIONS + ([f"missing or infinite raw value: {', '.join(empty)}"] if empty else [])
    if predicted == BENIGN:
        limitations = [*limitations, "the detector labelled this record Benign; no alarm was raised"]
    return {
        "alert_id": alert_id,
        "record_type": "offline_detector_observation" if predicted == BENIGN else "detector_alert",
        "predicted_class": predicted,
        "probabilities": {c: round(float(prediction[f"p_{c}"]), 4) for c in classes},
        "score_type": "raw_softmax",
        "model_id": model_id,
        "evidence": [{"evidence_id": f"{alert_id}-E{i:02d}", "feature": f, "value": v}
                     for i, (f, v) in enumerate(values.items(), 1)],
        "asset_context": {"device": None, "product": None, "version": None, "address": None, "timestamp": None},
        "evidence_limitations": limitations}


def main():
    ap = argparse.ArgumentParser(description="Aşama 10: yedi alert'lik batch. Varsayılan: test (final); --pilot: validation.")
    ap.add_argument("--config", default="configs/protocol.yaml")
    ap.add_argument("--pilot", action="store_true", help="Pilot alert'leri validation'dan üretir; test okunmaz.")
    ap.add_argument("--chunksize", type=int, default=1_000_000)
    args = ap.parse_args()
    t0 = time.time()

    # ---------------- 1. Kontroller ----------------
    print("[1/4] Girdi kontrolleri...")
    missing = [p for p in ("pyarrow", "jsonschema") if importlib.util.find_spec(p) is None]
    if missing:
        sys.exit(f"[HATA] Eksik paket: {missing}. Komutu .venv\\Scripts\\python ile çalıştır.")
    from jsonschema import Draft202012Validator
    check_round_sig()
    with open(args.config, "rb") as f:
        cfg_bytes = f.read()
    cfg = yaml.safe_load(cfg_bytes.decode("utf-8"))
    ds, al, classes = cfg["dataset"], cfg["alerts"], list(cfg["dataset"]["classes"])
    kind, split = ("pilot", "val") if args.pilot else ("final", "test")
    prefix, id_letter, batch_id = ("pilot_" if args.pilot else ""), al["id_prefix"][kind], al["batch_id"][kind]
    if al["per_attack_family"] != 1 or al["n_alerts"] != len(classes) - 1:
        sys.exit("[HATA] Seçim kuralı aile başına 1, toplam 7 kayıt içindir; configs/protocol.yaml -> alerts farklı.")

    evaluation = read_json(f"results/09_ids/evaluation_manifest_{'trainval' if args.pilot else 'test'}.json")
    if not args.pilot:
        check_final(evaluation)
    audit = read_json("results/audit_v2/dataset_manifest.json")
    split_man = read_json("results/04_split_v2/split_manifest.json")
    lock = read_json("artifacts/checkpoint_manifest.json")
    agent = lock["agent_checkpoint"]
    model_id = f"{agent['model']}_seed{agent['seed']}"
    features, assign_path = preprocess.check_inputs(audit, split_man, ds)
    if evaluation["checkpoint_lock_run_id"] != lock["run_id"] or len({evaluation["settings"]["split_hash"], lock["split_hash"],
                                                                      split_man["split_hash"]}) != 1:
        sys.exit("[DUR] Değerlendirme, checkpoint kilidi ve split birbirine ait değil.")
    if evaluation["settings"]["classes"] != classes or evaluation["settings"]["features"] != features:
        sys.exit("[DUR] Sınıf ya da feature sırası Aşama 09'dan farklı.")
    schema = read_json(SCHEMA)
    Draft202012Validator.check_schema(schema)
    if schema["$defs"]["class"]["enum"] != classes or schema["$defs"]["feature"]["enum"] != features:
        sys.exit("[DUR] alert_schema.json içindeki sınıflar ya da feature'lar veriyle aynı değil.")

    # ---------------- 2. Seçim ----------------
    print(f"[2/4] {split} setinden seçim (seed {al['seed']})...")
    pred_path = f"data/predictions_v2/{split}/{model_id}.parquet"
    if not os.path.exists(pred_path) or sha256_file(pred_path) != evaluation["prediction_files"].get(pred_path):
        sys.exit(f"[DUR] {pred_path} yok ya da Aşama 09 manifestinden farklı.")
    pred = pd.read_parquet(pred_path)
    row_id, y = pred["row_id"].to_numpy(), pred["y_true"].to_numpy()
    code = load_split_codes(assign_path, split_man, audit["n_rows"])
    if not np.array_equal(np.sort(row_id), np.flatnonzero(code == SPLITS.index(split))):
        sys.exit(f"[DUR] Tahmin dosyasının satırları {split} setiyle aynı değil.")
    if not np.array_equal(pred[[f"p_{c}" for c in classes]].to_numpy().argmax(1), pred["y_pred"].to_numpy()):
        sys.exit("[DUR] Tahmin edilen sınıf en yüksek olasılıklı sınıf değil.")
    rows = select_rows(row_id, y, classes, al["seed"])
    picked = pred.set_index("row_id").loc[rows]
    del pred

    # ---------------- 3. Ham değerler ve gold bilgisi ----------------
    print("[3/4] Ham değerler okunuyor, near-duplicate işareti hesaplanıyor...")
    values, near = scan_features(ds, audit, code, features, rows, cfg["near_duplicate"]["primary_digits"], args.chunksize)
    lines = read_lines(ds["csv"], rows, audit["columns"])
    assign = pd.read_parquet(assign_path, columns=["row_id", "in_conflict_group"]).set_index("row_id")["in_conflict_group"].loc[rows]
    mapping = pd.read_csv(ds["label_mapping"], dtype=str)
    mapping = dict(zip(mapping["raw_label"].str.strip().str.upper(), mapping["main_class"]))
    alerts, gold = [], []
    for n, r in enumerate(rows, 1):
        alert_id, cells, p = f"{id_letter}{n:04d}", lines[r], picked.loc[r]
        as_float = np.array([np.nan if (v := to_number(cells[f])) is None else v for f in features], dtype=np.float64)
        expected = np.where(np.isfinite(values[r]), values[r], np.nan)
        subtype = cells[ds["label_col"]].strip().upper()
        # Metin olarak okunan satır doğru satır mı: feature'lar ve ana sınıf ayrı kaynaklarla karşılaştırılır
        if not np.allclose(as_float, expected, rtol=1e-12, atol=0, equal_nan=True) or mapping.get(subtype) != classes[int(p["y_true"])]:
            sys.exit(f"[DUR] {alert_id}: CSV satırı tahmin dosyasıyla uyuşmuyor.")
        alerts.append(build_alert(alert_id, cells, p, features, classes, model_id))
        gold.append({"alert_id": alert_id, "row_id": r, "main_class": mapping[subtype], "subtype": subtype,
                     "in_conflict_group": bool(assign.loc[r]), "near_duplicate_in_train": near[r]})
    if len(set(rows)) != al["n_alerts"] or {g["main_class"] for g in gold} != set(classes) - {BENIGN}:
        sys.exit("[DUR] Seçim yedi farklı ailenin birer kaydından oluşmuyor.")

    batch = {"schema_version": schema["properties"]["schema_version"]["const"], "batch_id": batch_id, "alerts": alerts}
    errors = [f"{'/'.join(map(str, e.absolute_path))}: {e.message}" for e in Draft202012Validator(schema).iter_errors(batch)]
    if errors or any([e["feature"] for e in a["evidence"]] != features for a in alerts):
        sys.exit("[DUR] Batch şemaya uymuyor:\n  - " + "\n  - ".join(errors or ["feature sırası farklı"]))

    # ---------------- 4. Yazma ----------------
    print("[4/4] Dosyalar...")
    buffer = io.StringIO()
    pd.DataFrame(gold).to_csv(buffer, index=False, lineterminator="\n")
    batch_path, gold_path = f"{OUT_DIR}/{prefix}alerts_batch.json", f"{GOLD_DIR}/gold{'_pilot' if args.pilot else ''}.csv"
    manifest_path = f"{OUT_DIR}/{prefix}alert_manifest.json"
    content = {batch_path: (json.dumps(batch, indent=2, ensure_ascii=False, allow_nan=False) + "\n").encode("utf-8"),
               gold_path: buffer.getvalue().encode("utf-8")}
    new = {p: hashlib.sha256(b).hexdigest() for p, b in content.items()}
    if os.path.exists(manifest_path):
        old = read_json(manifest_path)["files"]
        same = all(old.get(p) == h and os.path.exists(p) and sha256_file(p) == h for p, h in new.items())
        if not same:
            sys.exit(f"[DUR] {manifest_path} zaten var ve yeniden üretim FARKLI sonuç verdi ya da bir dosya değişmiş. "
                     "Hiçbir dosya değiştirilmedi.")
        print(f"[OK] {manifest_path} zaten var; yeniden üretim aynı sonucu verdi. Hiçbir dosya değiştirilmedi.")
        return
    os.makedirs(GOLD_DIR, exist_ok=True)
    if git("check-ignore", gold_path) is None:
        sys.exit(f"[DUR] {gold_path} Git tarafından yok sayılmıyor; .gitignore'u kontrol et.")
    for path, data in content.items():
        with open(path, "wb") as f:
            f.write(data)
    now = datetime.now(timezone.utc)
    # En son yazılır: varlığı batch'in eksiksiz üretildiğini gösterir
    write_json({
        "run_id": now.strftime(f"alerts_{kind}_%Y%m%dT%H%M%SZ"), "created_at_utc": now.isoformat(timespec="seconds"),
        "git_commit": git("rev-parse", "HEAD"), "git_dirty_tracked": bool(git("status", "--porcelain", "--untracked-files=no")),
        "config_sha256": hashlib.sha256(cfg_bytes).hexdigest(), "kind": kind, "source_split": split, "seed": al["seed"],
        "batch_id": batch_id, "alert_ids": [a["alert_id"] for a in alerts], "selection_rule": RULE,
        "selection_rule_git_blob": git("hash-object", RULE), "schema_git_blob": git("hash-object", SCHEMA),
        "evaluation_run_id": evaluation["run_id"], "prediction_file": pred_path, "prediction_sha256": sha256_file(pred_path),
        "model_id": model_id, "checkpoint_sha256": agent["sha256"], "checkpoint_lock_run_id": lock["run_id"],
        "split_hash": split_man["split_hash"], "csv_sha256": audit["sha256"], "files": new,
        "gold_note": "private; yalnız offline değerlendirici okur, Git dışında", "hardware": hardware(),
        "versions": {"python": sys.version.split()[0], "numpy": np.__version__, "pandas": pd.__version__},
        "elapsed_s": round(time.time() - t0, 1)}, manifest_path)

    # Gerçek sınıf ve tahminin doğruluğu bilerek yazdırılmaz
    print(pd.DataFrame([{"alert_id": a["alert_id"], "tahmin": a["predicted_class"], "olasılık": max(a["probabilities"].values()),
                         "tür": a["record_type"], "boş değer": sum(e["value"] is None for e in a["evidence"])}
                        for a in alerts]).to_string(index=False))
    print(f"SHA-256 {batch_path}: {new[batch_path]}")
    print(f"[OK] {batch_path}, {manifest_path} yazıldı. Gold dosyası private: {gold_path} ({time.time() - t0:.0f} sn)")


if __name__ == "__main__":
    main()
