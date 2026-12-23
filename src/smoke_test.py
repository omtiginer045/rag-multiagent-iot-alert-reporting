"""
Aşama 06 - Dört modelin denemesi (smoke test), majority baseline ve donanım ölçümü

Girdi : Aşama 05 çıktıları (results/05_preprocess_v2, data/processed_v2/train.parquet ve val.parquet).
Ayar  : configs/protocol.yaml -> smoke_test, random_search.

Kullanım:
    # 1) 100k kesit denemesi
    python src/smoke_test.py --preprocess-dir results/05_preprocess_v2_sample --artifacts artifacts/preprocess_v2_sample --allow-partial
    # 2) Tam veri
    python src/smoke_test.py

Test seti OKUNMAZ. Pilot, train ve validation'dan sabit seed ile, doğal sınıf dağılımı korunarak seçilir.

Her model için kontroller (biri sağlanmazsa betik DURUR):
  - Girdi/çıktı şekli, sonlu çıktı, olasılık toplamı 1, etiket tipi ve aralığı.
  - Softmax ve loss uyumu: loss, olasılıklardan elle hesaplanan -log p(doğru sınıf) ortalamasına eşit.
  - Bir epoch eğitimde loss ve gradyan sonlu.
  - Checkpoint kaydedilip yeni modele yüklendiğinde tahminler aynı.
  - Train'in en uç değerli satırlarında loss ve gradyan sonlu (docs/limitations.md L9).
  - En büyük ayarlar bile parametre sınırının altında.
Donanım ölçümü: model ve batch boyutu başına eğitim hızı, GPU belleği ve tam veride bir epoch süresi tahmini.

Pilot Macro-F1 değerleri yalnız kodun çalıştığını gösterir; model karşılaştırması ya da sonuç DEĞİLDİR.

Çıktılar (results/06_models_v2/): model_summaries/*.txt, majority_baseline.json, benchmark.csv, smoke_report.md,
smoke_test.json (en son yazılır). Deneme checkpoint'leri Git dışında: data/interim/<out klasörü>/.
"""
import argparse
import hashlib
import importlib.util
import os
import platform
import sys
import time
from datetime import datetime, timezone

import numpy as np
import pandas as pd
import yaml

from preprocess import batches, read_json, write_json
from split_data import git, hardware, sha256_file

SETS = ("train", "val")


# ----------------------------------------------------------------------------- veri
def check_inputs(man, features, encoder, classes, partial):
    """Aşama 05 çıktıları tam ve tutarlı mı?"""
    if man["partial"] != partial:
        sys.exit("[DUR] --allow-partial yalnız ve mutlaka kesit denemesinde kullanılır "
                 f"(ön işleme kesit mi: {man['partial']}).")
    if encoder["classes"] != classes or len(features) != man["n_features"]:
        sys.exit("[DUR] Etiket sırası ya da feature sayısı Aşama 05 ile uyuşmuyor.")
    for name in SETS:
        f = man["files"][f"{name}.parquet"]
        if not os.path.exists(f["path"]):
            sys.exit(f"[HATA] Dosya yok: {f['path']}")
        if sha256_file(f["path"]) != f["sha256"]:
            sys.exit(f"[DUR] {f['path']} SHA-256 değeri Aşama 05 manifestinden farklı.")


def stratified_indices(y, n, k, rng):
    """Doğal sınıf oranlarını koruyan n satır (en büyük kalan yöntemi); her sınıftan en az bir satır."""
    counts = np.bincount(y, minlength=k)
    if (counts == 0).any():
        sys.exit(f"[DUR] Veride bulunmayan sınıf var: {counts.tolist()}")
    if n >= len(y):
        return np.arange(len(y))
    exact = counts * n / len(y)
    take = np.maximum(np.floor(exact).astype(np.int64), 1)
    short = max(n - int(take.sum()), 0)
    take[np.argsort(-(exact - np.floor(exact)), kind="stable")[:short]] += 1
    return np.sort(np.concatenate([rng.choice(np.flatnonzero(y == c), take[c], replace=False) for c in range(k)]))


def load_rows(pq, path, features, idx, n_extreme=0):
    """Seçilen satırlar ve istenirse mutlak değeri en büyük n_extreme satır. Dosya parça parça okunur."""
    X_sel, y_sel, X_ext, y_ext = [], [], [], []
    start = 0
    for _, y, X in batches(pq, path, features):
        lo, hi = np.searchsorted(idx, [start, start + len(y)])
        sel = idx[lo:hi] - start
        X_sel.append(X[sel])
        y_sel.append(y[sel])
        if n_extreme:
            top = np.argsort(np.abs(X).max(1))[-n_extreme:]
            X_ext.append(X[top])
            y_ext.append(y[top])
        start += len(y)
    selected = np.concatenate(X_sel), np.concatenate(y_sel).astype(np.int64)
    if not n_extreme:
        return selected, None
    X_ext, y_ext = np.concatenate(X_ext), np.concatenate(y_ext).astype(np.int64)
    top = np.argsort(np.abs(X_ext).max(1))[-n_extreme:]
    return selected, (X_ext[top], y_ext[top])


def majority_baseline(y_train, y_val, classes):
    """Her satıra train'in en kalabalık sınıfını veren referans; bütün validation üzerinde."""
    from sklearn.metrics import accuracy_score, f1_score
    k = len(classes)
    major = int(np.bincount(y_train, minlength=k).argmax())
    pred = np.full(len(y_val), major)
    score = lambda avg: f1_score(y_val, pred, labels=list(range(k)), average=avg, zero_division=0)
    return {"majority_class": classes[major], "chosen_on": "train", "evaluated_on": "val", "n_rows": len(y_val),
            "accuracy": round(float(accuracy_score(y_val, pred)), 6), "macro_f1": round(float(score("macro")), 6),
            "f1_per_class": dict(zip(classes, score(None).round(6).tolist()))}


# ----------------------------------------------------------------------------- ana akış
def main():
    ap = argparse.ArgumentParser(description="Aşama 06: dört modelin denemesi, majority baseline, donanım ölçümü.")
    ap.add_argument("--config", default="configs/protocol.yaml")
    ap.add_argument("--preprocess-dir", default="results/05_preprocess_v2")
    ap.add_argument("--artifacts", default="artifacts/preprocess_v2", help="Aşama 05 nesnelerinin klasörü.")
    ap.add_argument("--out", default=None, help="Varsayılan: results/06_models_v2 (kesitte _sample).")
    ap.add_argument("--device", default="cuda", choices=["cuda", "cpu"])
    ap.add_argument("--allow-partial", action="store_true", help="Kesit verisi üzerinde denemeye izin ver.")
    ap.add_argument("--force", action="store_true", help="Var olan tam veri çıktısının üzerine yaz.")
    args = ap.parse_args()
    t0 = time.time()
    lap = lambda: f"({time.time() - t0:,.0f} s)"

    # ---------------- 1. Kontroller ----------------
    print("[1/5] Paket, ayar ve girdi kontrolleri...")
    missing = [p for p in ("pyarrow", "tabulate", "sklearn", "torch") if importlib.util.find_spec(p) is None]
    if missing:
        sys.exit(f"[HATA] Eksik paket: {missing}. Komutu .venv\\Scripts\\python ile çalıştır.")
    import pyarrow.parquet as pq
    from training import (evaluate, make_optimizer, predict_logits, set_seed, train_epoch, train_step)
    import torch
    from torch import nn
    from models import build_model, count_parameters, summary, to_input

    if args.device == "cuda" and not torch.cuda.is_available():
        sys.exit("[HATA] GPU görünmüyor. Sürücüyü kontrol et ya da --device cpu ile dene.")
    device = torch.device(args.device)
    with open(args.config, "rb") as f:
        cfg_bytes = f.read()
    cfg = yaml.safe_load(cfg_bytes.decode("utf-8"))
    st, rs, names = cfg["smoke_test"], cfg["random_search"], cfg["models"]
    classes, k = list(cfg["dataset"]["classes"]), len(cfg["dataset"]["classes"])

    base = "results/06_models_v2"
    args.out = args.out or base + ("_sample" if args.allow_partial else "")
    if args.allow_partial and os.path.normpath(args.out) == os.path.normpath(base):
        sys.exit(f"[DUR] Kesit denemesi gerçek çıktı klasörüne yazamaz: {base}")
    out = lambda name: os.path.join(args.out, name)
    if os.path.exists(out("smoke_test.json")) and not (args.allow_partial or args.force):
        sys.exit(f"[DUR] {out('smoke_test.json')} zaten var. Üzerine yazmak için --force.")
    man = read_json(os.path.join(args.preprocess_dir, "preprocess_manifest.json"))
    features = read_json(os.path.join(args.artifacts, "feature_order.json"))
    check_inputs(man, features, read_json(os.path.join(args.artifacts, "label_encoder.json")), classes,
                 args.allow_partial)
    n_feat, path = len(features), {s: man["files"][f"{s}.parquet"]["path"] for s in SETS}
    ckpt_dir = os.path.join("data", "interim", os.path.basename(os.path.normpath(args.out)))
    for d in (args.out, out("model_summaries"), ckpt_dir):
        os.makedirs(d, exist_ok=True)
    print(f"      tamam; cihaz: {torch.cuda.get_device_name(0) if args.device == 'cuda' else 'CPU'} {lap()}")

    # ---------------- 2. Majority baseline ve pilot ----------------
    print("[2/5] Majority baseline ve pilot veri...")
    y_all = {s: pq.read_table(path[s], columns=["y"]).column(0).to_numpy() for s in SETS}
    if any(len(y_all[s]) != man["n_rows"][s] for s in SETS):
        sys.exit("[DUR] Satır sayıları Aşama 05 manifestinden farklı.")
    baseline = majority_baseline(y_all["train"], y_all["val"], classes)
    rng = np.random.default_rng(st["seed"])
    data = {}
    for s in SETS:
        idx = stratified_indices(y_all[s], st["pilot_rows"][s], k, rng)
        (X, y), ext = load_rows(pq, path[s], features, idx, st["extreme_rows"] if s == "train" else 0)
        if not np.array_equal(y, y_all[s][idx]):
            sys.exit(f"[DUR] İç kontrol: {s} pilotunun etiketleri yanlış satırlardan geldi.")
        data[s] = torch.from_numpy(X), torch.from_numpy(y)
        if ext:
            X_ext, y_ext = torch.from_numpy(ext[0]).to(device), torch.from_numpy(ext[1]).to(device)
    del y_all
    (Xt, yt), (Xv, yv) = data["train"], data["val"]
    pilot = {s: dict(zip(classes, torch.bincount(data[s][1], minlength=k).tolist())) for s in SETS}
    print(f"      pilot: train {len(yt):,}, val {len(yv):,}; her sınıf var {lap()}")

    # ---------------- 3. Deneme ----------------
    print("[3/5] Dört model deneniyor (forward, bir epoch, checkpoint, uç değerler)...")
    results = []
    for name in names:
        t1 = time.time()
        mcfg = st["configs"]["template"][name]
        set_seed(st["seed"])
        model = build_model(name, mcfg, n_feat, k).to(device)
        with open(out(f"model_summaries/{name}.txt"), "w", encoding="utf-8") as f:
            f.write(summary(name, mcfg, model, n_feat, k, device))

        # Şekiller, olasılıklar, softmax-loss uyumu
        model.eval()
        xb, yb = Xt[:st["batch_size"]].to(device), yt[:st["batch_size"]].to(device)
        with torch.inference_mode():
            x_in = to_input(name, xb)
            logits = model(x_in)
            prob = torch.softmax(logits, 1)
        want_in = (len(yb), n_feat) if name == "DNN" else (len(yb), n_feat, 1)
        if tuple(x_in.shape) != want_in or tuple(logits.shape) != (len(yb), k):
            sys.exit(f"[DUR] {name}: şekil hatalı. Girdi {tuple(x_in.shape)}, çıktı {tuple(logits.shape)}")
        if yb.dtype != torch.int64 or yb.ndim != 1 or yb.min() < 0 or yb.max() >= k:
            sys.exit(f"[DUR] {name}: etiketler 0..{k - 1} aralığında tek boyutlu int64 olmalı.")
        sum_error = (prob.sum(1) - 1).abs().max().item()
        if not torch.isfinite(logits).all() or sum_error > 1e-5:
            sys.exit(f"[DUR] {name}: çıktı sonlu değil ya da olasılık toplamı 1 değil (fark {sum_error}).")
        manual = -torch.softmax(logits.double(), 1)[torch.arange(len(yb), device=device), yb].log().mean()
        if abs(manual.item() - nn.functional.cross_entropy(logits.double(), yb).item()) > 1e-6:
            sys.exit(f"[DUR] {name}: softmax ve loss uyumsuz.")

        # Bir epoch eğitim
        before = evaluate(predict_logits(model, name, Xv, st["eval_batch_size"], device), yv, k)
        optimizer = make_optimizer(model, st["learning_rate"], st["l2"])
        try:
            train_loss, max_norm = train_epoch(model, name, Xt, yt, optimizer, st["batch_size"], st["clipnorm"],
                                               torch.Generator().manual_seed(st["seed"]), device)
        except FloatingPointError as e:
            sys.exit(f"[DUR] {e}")
        logits_v = predict_logits(model, name, Xv, st["eval_batch_size"], device)
        after = evaluate(logits_v, yv, k)
        if not np.isfinite([before["loss"], after["loss"]]).all():
            sys.exit(f"[DUR] {name}: validation loss sonlu değil.")

        # Checkpoint: kaydet, yeni modele yükle, tahminleri karşılaştır
        ckpt = os.path.join(ckpt_dir, f"{name}.pt")
        torch.save({"model": name, "config": mcfg, "n_features": n_feat, "n_classes": k,
                    "state_dict": model.state_dict()}, ckpt)
        saved = torch.load(ckpt, map_location=device, weights_only=True)
        loaded = build_model(saved["model"], saved["config"], saved["n_features"], saved["n_classes"]).to(device)
        loaded.load_state_dict(saved["state_dict"])
        logits_l = predict_logits(loaded, name, Xv, st["eval_batch_size"], device)
        diff = (torch.softmax(logits_v, 1) - torch.softmax(logits_l, 1)).abs().max().item()
        if diff > 1e-6 or not torch.equal(logits_v.argmax(1), logits_l.argmax(1)):
            sys.exit(f"[DUR] {name}: yüklenen checkpoint farklı tahmin veriyor (en büyük fark {diff}).")

        # Uç değerli satırlar: loss ve gradyan sonlu mu? (ağırlıklar güncellenmez)
        model.train()
        model.zero_grad(set_to_none=True)
        ext_loss = nn.functional.cross_entropy(model(to_input(name, X_ext)), y_ext)
        ext_loss.backward()
        ext_norm = nn.utils.clip_grad_norm_(model.parameters(), st["clipnorm"]).item()
        if not np.isfinite([ext_loss.item(), ext_norm]).all():
            sys.exit(f"[DUR] {name}: uç değerli satırlarda loss ya da gradyan sonlu değil.")

        results.append({
            "model": name, "n_parameters": count_parameters(model), "input_shape": ["N", *want_in[1:]],
            "output_shape": ["N", k], "val_loss_before": round(before["loss"], 4),
            "train_loss_epoch1": round(train_loss, 4), "val_loss_after": round(after["loss"], 4),
            "pilot_val_macro_f1": round(after["macro_f1"], 4), "max_grad_norm": round(max_norm, 2),
            "extreme_loss": round(ext_loss.item(), 4), "extreme_grad_norm": round(ext_norm, 2),
            "checkpoint_max_prob_diff": diff, "elapsed_s": round(time.time() - t1, 1)})
        print(f"      {name}: tamam {lap()}")

    # ---------------- 4. Donanım ölçümü ----------------
    print("[4/5] Eğitim hızı ve GPU belleği ölçülüyor (birkaç dakika sürebilir)...")
    bm, gpu = st["benchmark"], args.device == "cuda"
    vram = torch.cuda.get_device_properties(0).total_memory if gpu else None
    sync = torch.cuda.synchronize if gpu else (lambda: None)
    rows = []
    for name in names:
        for size, group in st["configs"].items():
            infer_rate = None
            for bs in bm["batch_sizes"]:
                set_seed(st["seed"])
                if gpu:
                    torch.cuda.empty_cache()
                    torch.cuda.reset_peak_memory_stats()
                row = {"model": name, "config": size, "batch_size": bs}
                model = optimizer = None
                try:
                    model = build_model(name, group[name], n_feat, k).to(device).train()
                    row["n_parameters"] = count_parameters(model)
                    if row["n_parameters"] > rs["max_trainable_params"]:
                        sys.exit(f"[DUR] {name} ({size}): {row['n_parameters']:,} parametre sınırı aşıyor.")
                    optimizer = make_optimizer(model, st["learning_rate"], st["l2"])
                    for step in range(bm["warmup_steps"] + bm["steps"]):
                        if step == bm["warmup_steps"]:
                            sync()
                            t1 = time.perf_counter()
                        idx = torch.randint(len(yt), (bs,))
                        train_step(model, name, Xt[idx].to(device), yt[idx].to(device), optimizer, st["clipnorm"])
                    sync()
                    rate = bm["steps"] * bs / (time.perf_counter() - t1)
                    if gpu:
                        row["peak_gpu_mb"] = round(torch.cuda.max_memory_reserved() / 2**20)
                    if infer_rate is None:               # validation hızı eğitim batch'inden bağımsız
                        predict_logits(model, name, Xv[:st["eval_batch_size"]], st["eval_batch_size"], device)
                        t1 = time.perf_counter()
                        predict_logits(model, name, Xv, st["eval_batch_size"], device)
                        infer_rate = len(yv) / (time.perf_counter() - t1)
                    minutes = (man["n_rows"]["train"] / rate + man["n_rows"]["val"] / infer_rate) / 60
                    row.update({"train_rows_per_s": round(rate), "est_epoch_min": round(minutes, 2),
                                "est_epochs_in_timeout": round(rs["trial_timeout_h"] * 60 / minutes, 1),
                                "status": "ok"})
                    if gpu and torch.cuda.max_memory_reserved() > vram:
                        row["status"] = "GPU belleği aşıldı (paylaşılan bellek)"
                except torch.cuda.OutOfMemoryError:
                    row["status"] = "OOM"
                del model, optimizer
                rows.append(row)
            print(f"      {name} ({size}): tamam {lap()}")
    bench = pd.DataFrame(rows)
    bench.to_csv(out("benchmark.csv"), index=False)

    # ---------------- 5. Rapor ----------------
    print("[5/5] Rapor...")
    now = datetime.now(timezone.utc)
    run = {
        "run_id": now.strftime("smoke_%Y%m%dT%H%M%SZ"), "created_at_utc": now.isoformat(timespec="seconds"),
        "git_commit": git("rev-parse", "HEAD"),
        "git_dirty_tracked": bool(git("status", "--porcelain", "--untracked-files=no")),
        "config": args.config, "config_sha256": hashlib.sha256(cfg_bytes).hexdigest(),
        "partial": man["partial"], "preprocess_run_id": man["run_id"], "split_hash": man["split_hash"],
        "preprocess_params_sha256": man["params_sha256"], "seed": st["seed"], "test_read": False}
    write_json({**run, **baseline}, out("majority_baseline.json"))
    record = {
        **run, "settings": st, "pilot_class_counts": pilot,
        "pilot_max_abs_input": round(Xt.abs().max().item(), 2),
        "extreme_max_abs_input": round(X_ext.abs().max().item(), 2),
        "models": results, "benchmark": rows, "device": args.device, "hardware": hardware(),
        "gpu": torch.cuda.get_device_name(0) if gpu else None, "gpu_total_mb": round(vram / 2**20) if gpu else None,
        "versions": {"python": platform.python_version(), "numpy": np.__version__, "torch": torch.__version__,
                     "cuda": torch.version.cuda},
        "elapsed_s": round(time.time() - t0, 1)}
    md = lambda d: d.to_markdown(index=False)
    lines = [
        "# Model denemesi raporu (Aşama 06)" + (" — KESİT DENEMESİ" if man["partial"] else ""), "",
        f"- Run ID: `{run['run_id']}` | Git commit: `{run['git_commit']}` | "
        f"Commit edilmemiş değişiklik: {'VAR' if run['git_dirty_tracked'] else 'yok'}",
        f"- Ön işleme: `{man['run_id']}` | Split hash: `{man['split_hash']}` | Seed: {st['seed']}",
        f"- Cihaz: {record['gpu'] or 'CPU'} | PyTorch {torch.__version__}",
        f"- Pilot: train {len(yt):,}, validation {len(yv):,} satır; test okunmadı",
        f"- En büyük mutlak girdi: pilot {record['pilot_max_abs_input']}, uç satırlar {record['extreme_max_abs_input']}",
        f"- Süre: {record['elapsed_s']:,} s", "",
        "Bütün kontroller geçti: şekiller, olasılık toplamı, softmax-loss uyumu, sonlu loss ve gradyan, "
        "checkpoint eşitliği, uç değerli satırlar.", "",
        "## Modeller (bir epoch, pilot veri)", "",
        md(pd.DataFrame(results).drop(columns=["output_shape"]).astype({"input_shape": str})), "",
        "**Pilot Macro-F1 bir sonuç değildir:** ayarlar elle seçildi, veri küçük, eğitim tek epoch. "
        "Modeller bu tabloya göre karşılaştırılmaz.", "",
        "## Majority baseline (bütün validation)", "",
        f"Her satıra `{baseline['majority_class']}` verilirse: accuracy {baseline['accuracy']}, "
        f"Macro-F1 {baseline['macro_f1']} ({baseline['n_rows']:,} satır).", "",
        "## Pilot sınıf sayıları", "",
        md(pd.DataFrame(pilot).rename_axis("class").reset_index()), "",
        "## Donanım ölçümü", "", md(bench), "",
        f"est_epoch_min: {man['n_rows']['train']:,} train ve {man['n_rows']['val']:,} validation satırı için hızdan "
        f"hesaplanan bir epoch süresi (dakika). est_epochs_in_timeout: {rs['trial_timeout_h']} saatlik deneme "
        "sınırına sığan epoch sayısı. Kısa ölçümden tahmindir; uzun eğitimde ısınma ve veri okuma süreyi artırabilir.",
    ]
    with open(out("smoke_report.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    # En son yazılır: varlığı denemenin eksiksiz tamamlandığını gösterir
    write_json(record, out("smoke_test.json"))
    print(f"[OK] Rapor: {out('smoke_report.md')} | süre {record['elapsed_s']:,} s")


if __name__ == "__main__":
    main()
