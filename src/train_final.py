"""
Aşama 08 - 20 final eğitim ve model kilidi (protokol Bölüm 08)

Girdi : Aşama 05 çıktıları (data/processed_v2/train.parquet ve val.parquet), configs/best_params.json. Test seti OKUNMAZ.
Ayar  : configs/protocol.yaml -> final_training, final_seeds.

Kullanım:
    # 1) 100k kesit denemesi (2 seed, 3 epoch)
    python src/train_final.py --preprocess-dir results/05_preprocess_v2_sample --artifacts artifacts/preprocess_v2_sample --allow-partial
    # 2) 20 final eğitim; istenirse tek model ya da süre sınırıyla parça parça
    python src/train_final.py
    python src/train_final.py --models DNN
    python src/train_final.py --hours 10

DURDURUP DEVAM ETME: Her epoch sonunda ağırlıklar, optimizer ve rastgelelik durumu kaydedilir. Ctrl+C, --hours ya da
kapanmadan sonra AYNI komut son biten epoch'tan devam eder.

Akış:
  1. Her model, dondurulan ayarlarıyla ve her seed ile (11, 22, 33, 44, 55) sıfırdan, train'in TAMAMIYLA eğitilir.
     Early stopping ve checkpoint ölçütü validation'ın tamamından hesaplanan Macro-F1'dir.
  2. En iyi epoch'un ağırlıkları kaydedilir, yeni bir modele yüklenir ve skorun aynı çıktığı doğrulanır. Train ve
     validation metrikleri bu modelle, inference modunda ve aynı yöntemle hesaplanır.
  3. Yirmi eğitim bitince model ailesi: beş validation Macro-F1'in ortalaması; eşitlikte az parametre, sonra alfabetik ad.
     Ajan checkpoint'i: seçilen ailenin validation Macro-F1 medyanındaki seed; eşitlikte küçük seed.
  4. En son artifacts/checkpoint_manifest.json yazılır. Bu dosya varken betik eğitim YAPMAZ (model kilidi).

Öğrenme eğrisindeki train değerleri her epoch sonunda train'in sabit bir alt örneğinde, inference modunda ölçülür
(final_training.train_curve); yalnız figür içindir, seçimi etkilemez. Eğitim sırasındaki loss ayrıca kaydedilir.

NaN/Inf çıkan eğitim kaydedilir ve betik DURUR: seed değiştirilmez, danışman kararı gerekir.

Çıktılar (results/08_final/): final_state.json (devam kaydı), final_runs.csv, val_per_class.csv,
training_logs/<model>_seed<NN>.csv, final_report.md; figures/F4_learning_curves.png ve .pdf.
Git dışında: artifacts/checkpoints/<model>_seed<NN>.pt, data/interim/08_final/ (yarım kalan eğitim).
"""
import argparse
import gc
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

from preprocess import read_json, write_json
from random_search import keep_awake, save_state
from smoke_test import SETS, check_inputs, load_rows, stratified_indices
from split_data import git, hardware, sha256_file

RUN_COLUMNS = ["model", "seed", "trial_id", "n_params", "best_epoch", "epochs_run", "stopped_by", "val_macro_f1",
               "val_loss", "val_accuracy", "train_macro_f1", "train_loss", "train_accuracy", "duration_s", "resumes",
               "checkpoint", "sha256", "git_commit", "finished_at_utc"]


def json_hash(obj):
    """İçerik özeti; Git'in satır sonu değişikliğinden etkilenmez."""
    return hashlib.sha256(json.dumps(obj, sort_keys=True).encode()).hexdigest()


# ----------------------------------------------------------------------------- eğitim
def save_torch(obj, path):
    """Önce geçici dosyaya yazar: kapanma anında eski dosya bozulmaz."""
    import torch
    torch.save(obj, path + ".tmp")
    for _ in range(60):
        try:
            os.replace(path + ".tmp", path)
            return
        except PermissionError:                    # Windows: dosyayı kısa süreliğine başka program tutabilir
            time.sleep(1)
    sys.exit(f"\n[DUR] {path} yazılamadı (dosya başka programda açık). Aynı komutu yeniden çalıştır.")


def train_one(name, params, seed, data, n_feat, k, ft, device, resume_path, tag, out_of_time, progress):
    """Bir modeli sıfırdan ya da yarım kalan epoch kaydından eğitir. Süre dolarsa None döner; kayıt durur."""
    import torch
    from models import build_model, count_parameters
    from training import evaluate, make_optimizer, predict_logits, set_seed, train_epoch
    hp = params["training"]
    set_seed(seed)
    model = build_model(name, params["config"], n_feat, k).to(device)
    if count_parameters(model) != params["n_params"]:
        sys.exit(f"[DUR] {name}: parametre sayısı best_params.json'dan farklı.")
    optimizer = make_optimizer(model, hp["learning_rate"], hp["l2"])
    generator = torch.Generator().manual_seed(seed)
    epochs, best, resumes = [], None, 0
    if os.path.exists(resume_path):
        r = torch.load(resume_path, map_location="cpu", weights_only=True)
        if r["tag"] != tag:
            sys.exit(f"[DUR] {resume_path} başka ayarlarla oluşmuş; devam edilemez.")
        model.load_state_dict(r["model"])
        optimizer.load_state_dict(r["optimizer"])
        generator.set_state(r["generator"])
        torch.set_rng_state(r["rng"])
        if device.type == "cuda":
            torch.cuda.set_rng_state(r["cuda_rng"], device)
        epochs, best, resumes = r["epochs"], r["best"], r["resumes"] + 1
        progress(f"epoch {len(epochs)} sonrasından devam ediliyor")
    start = len(epochs)
    before, t0 = epochs[-1]["elapsed_s"] if epochs else 0.0, time.perf_counter()

    def score(split):
        X, y = data[split]
        return evaluate(predict_logits(model, name, X, ft["eval_batch_size"], device), y, k)

    while True:
        if epochs and len(epochs) - best["epoch"] >= ft["patience"]:
            stopped_by = "patience"
            break
        if len(epochs) >= ft["max_epochs"]:
            stopped_by = "max_epochs"
            break
        if len(epochs) > start and out_of_time():      # her oturumda en az bir epoch ilerler
            return None
        epoch = len(epochs) + 1
        running_loss, max_norm = train_epoch(model, name, *data["train"], optimizer, hp["batch_size"], hp["clipnorm"],
                                             generator, device)
        curve, val = score("curve"), score("val")
        if not np.isfinite([curve["loss"], val["loss"], val["macro_f1"]]).all():
            raise FloatingPointError(f"epoch {epoch}: loss ya da Macro-F1 sonlu değil")
        elapsed = before + time.perf_counter() - t0
        epochs.append({"epoch": epoch, "running_train_loss": round(running_loss, 6),
                       "curve_train_loss": round(curve["loss"], 6), "curve_train_macro_f1": round(curve["macro_f1"], 6),
                       "val_loss": round(val["loss"], 6), "val_macro_f1": round(val["macro_f1"], 6),
                       "max_grad_norm": round(max_norm, 4), "elapsed_s": round(elapsed, 1)})
        if best is None or val["macro_f1"] > best["val_macro_f1"]:
            best = {"epoch": epoch, "val_macro_f1": val["macro_f1"],
                    "state_dict": {n: v.detach().cpu().clone() for n, v in model.state_dict().items()}}
        save_torch({"tag": tag, "model": model.state_dict(), "optimizer": optimizer.state_dict(),
                    "generator": generator.get_state(), "rng": torch.get_rng_state(),
                    "cuda_rng": torch.cuda.get_rng_state(device) if device.type == "cuda" else None,
                    "epochs": epochs, "best": best, "resumes": resumes}, resume_path)
        progress(f"epoch {epoch}, Macro-F1 {val['macro_f1']:.4f} (en iyi {best['val_macro_f1']:.4f}, "
                 f"epoch {best['epoch']}), {elapsed / 60:.1f} dk")
    return {"epochs": epochs, "best": best, "stopped_by": stopped_by, "resumes": resumes}


def checkpoint_metrics(path, data, classes, eval_batch_size, device):
    """Kaydedilen checkpoint'i yeni modele yükler; train'in ve validation'ın tamamında aynı yöntemle ölçer."""
    import torch
    from sklearn.metrics import accuracy_score, precision_recall_fscore_support
    from models import build_model
    from training import evaluate, predict_logits
    c, k = torch.load(path, map_location="cpu", weights_only=True), len(classes)
    model = build_model(c["model"], c["config"], c["n_features"], k).to(device)
    model.load_state_dict(c["state_dict"])
    result = {}
    for split in SETS:
        X, y = data[split]
        y = y.cpu()
        logits = predict_logits(model, c["model"], X, eval_batch_size, device)
        score, pred = evaluate(logits, y, k), logits.argmax(1).numpy()
        result.update({f"{split}_macro_f1": round(score["macro_f1"], 6), f"{split}_loss": round(score["loss"], 6),
                       f"{split}_accuracy": round(float(accuracy_score(y.numpy(), pred)), 6)})
    # Döngü validation ile biter: aşağıdaki sınıf bazlı değerler validation'a aittir
    p, r, f, n = precision_recall_fscore_support(y.numpy(), pred, labels=list(range(k)), zero_division=0)
    result["val_per_class"] = [{"class": name, "precision": round(float(p[i]), 6), "recall": round(float(r[i]), 6),
                                "f1": round(float(f[i]), 6), "support": int(n[i])} for i, name in enumerate(classes)]
    return result


# ----------------------------------------------------------------------------- seçim
def select(runs, names):
    """Model ailesi ve ajan checkpoint'i; yalnız validation Macro-F1 (protokol Bölüm 08)."""
    families = []
    for name in names:
        group = [r for r in runs if r["model"] == name]
        f1 = [r["val_macro_f1"] for r in group]
        families.append({"model": name, "n_params": group[0]["n_params"], "n_seeds": len(group),
                         "mean_val_macro_f1": round(float(np.mean(f1)), 6),
                         "sd_val_macro_f1": round(float(np.std(f1, ddof=1)), 6),
                         "min": min(f1), "max": max(f1)})
    families.sort(key=lambda r: (-r["mean_val_macro_f1"], r["n_params"], r["model"]))
    group = [r for r in runs if r["model"] == families[0]["model"]]
    median = sorted(r["val_macro_f1"] for r in group)[(len(group) - 1) // 2]
    agent = min((r for r in group if r["val_macro_f1"] == median), key=lambda r: r["seed"])
    return families, agent


# ----------------------------------------------------------------------------- çıktı
def export_tables(runs, out):
    """CSV dosyaları. Biri Excel'de açıksa uyarır ve False döner; asıl kayıt final_state.json'dadır."""
    tables = {"final_runs.csv": pd.DataFrame(runs, columns=RUN_COLUMNS),
              "val_per_class.csv": pd.DataFrame([{"model": r["model"], "seed": r["seed"], **c}
                                                 for r in runs for c in r["val_per_class"]])}
    tables.update({f"training_logs/{r['model']}_seed{r['seed']}.csv": pd.DataFrame(r["epochs"]) for r in runs})
    ok = True
    for name, table in tables.items():
        try:
            table.to_csv(out(name), index=False)
        except PermissionError:
            print(f"\n[UYARI] {out(name)} açık olduğu için güncellenemedi (Excel'i kapat). Eğitim sürüyor.")
            ok = False
    return ok


def draw_figure(runs, names, stem):
    """F4: epoch -> loss ve Macro-F1; train ve validation. Her ince çizgi bir seed, nokta en iyi epoch'tur."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D
    from matplotlib.ticker import MaxNLocator
    blue, orange, ink, muted, grid = "#257de0", "#f47230", "#191919", "#666666", "#e7e7e7"
    plt.rcParams.update({"font.size": 8, "text.color": ink, "axes.labelcolor": muted, "xtick.color": muted,
                         "ytick.color": muted, "axes.edgecolor": grid, "pdf.fonttype": 42})
    fig, axes = plt.subplots(2, len(names), figsize=(7.2, 4), sharey="row", squeeze=False)
    for col, name in enumerate(names):
        for row, metric in enumerate(("loss", "macro_f1")):
            ax = axes[row, col]
            for r in (r for r in runs if r["model"] == name):
                x = [e["epoch"] for e in r["epochs"]]
                val = [e[f"val_{metric}"] for e in r["epochs"]]
                ax.plot(x, [e[f"curve_train_{metric}"] for e in r["epochs"]], color=orange, linewidth=0.8, alpha=0.7)
                ax.plot(x, val, color=blue, linewidth=0.8, alpha=0.7)
                ax.plot(r["best_epoch"], val[r["best_epoch"] - 1], "o", color=blue, markersize=3.5,
                        markeredgecolor="white", markeredgewidth=0.5, zorder=4)
            ax.xaxis.set_major_locator(MaxNLocator(4, integer=True))
            ax.grid(axis="y", color=grid, linewidth=0.6)
            ax.set_axisbelow(True)
            ax.spines[["top", "right", "left"]].set_visible(False)
            ax.tick_params(length=0)
        axes[0, col].set_title(name, loc="left", fontsize=9, color=ink)
    axes[0, 0].set_ylabel("Loss")
    axes[1, 0].set_ylabel("Macro-F1")
    fig.legend(handles=[Line2D([], [], color=orange, linewidth=1.5, label="Train (fixed subset)"),
                        Line2D([], [], color=blue, linewidth=1.5, label="Validation"),
                        Line2D([], [], color=blue, marker="o", linestyle="none", markersize=4, label="Best epoch")],
               loc="upper center", ncol=3, frameon=False, bbox_to_anchor=(0.5, 1.0))
    fig.supxlabel("Epoch", fontsize=8, color=muted)
    fig.tight_layout(rect=(0, 0, 1, 0.94))
    os.makedirs(os.path.dirname(stem), exist_ok=True)
    fig.savefig(stem + ".png", dpi=400, bbox_inches="tight")
    fig.savefig(stem + ".pdf", bbox_inches="tight")
    plt.close(fig)


# ----------------------------------------------------------------------------- ana akış
def main():
    ap = argparse.ArgumentParser(description="Aşama 08: 20 final eğitim ve model kilidi (train ve validation; test okunmaz).")
    ap.add_argument("--config", default="configs/protocol.yaml")
    ap.add_argument("--best-params", default="configs/best_params.json", help="Aşama 07'de dondurulan ayarlar.")
    ap.add_argument("--preprocess-dir", default="results/05_preprocess_v2")
    ap.add_argument("--artifacts", default="artifacts/preprocess_v2", help="Aşama 05 nesnelerinin klasörü.")
    ap.add_argument("--models", nargs="+", default=None, help="Yalnız bu modeller (örn. DNN GRU). Varsayılan: dördü.")
    ap.add_argument("--hours", type=float, default=None, help="Bu süre dolunca epoch sonunda kaydedip çık (0: tek epoch).")
    ap.add_argument("--device", default="cuda", choices=["cuda", "cpu"])
    ap.add_argument("--allow-partial", action="store_true", help="Kesit verisinde küçültülmüş ayarla dene.")
    ap.add_argument("--restart", action="store_true", help="Yalnız kesit denemesinde: eski kaydı silip baştan başla.")
    args = ap.parse_args()
    t0 = time.time()
    lap = lambda: f"({(time.time() - t0) / 60:,.0f} dk)"

    # ---------------- 1. Kontroller ----------------
    print("[1/4] Paket, ayar ve girdi kontrolleri...")
    missing = [p for p in ("pyarrow", "tabulate", "sklearn", "torch", "matplotlib") if importlib.util.find_spec(p) is None]
    if missing:
        sys.exit(f"[HATA] Eksik paket: {missing}. Komutu .venv\\Scripts\\python ile çalıştır.")
    import pyarrow.parquet as pq
    import training                                # torch'tan önce: deterministik CUDA ayarını yapar
    import torch

    if args.device == "cuda" and not torch.cuda.is_available():
        sys.exit("[HATA] GPU görünmüyor. Sürücüyü kontrol et.")
    device = torch.device(args.device)
    with open(args.config, "rb") as f:
        cfg_bytes = f.read()
    cfg = yaml.safe_load(cfg_bytes.decode("utf-8"))
    names, classes = cfg["models"], list(cfg["dataset"]["classes"])
    ft, seeds, k = dict(cfg["final_training"]), cfg["final_seeds"], len(classes)
    sample = ft.pop("sample_run")
    if args.allow_partial:
        seeds = sample["seeds"]
        ft["max_epochs"] = sample["max_epochs"]
    if ft["monitor"] != "val_macro_f1":
        sys.exit("[HATA] Bu betik yalnız val_macro_f1 ile seçim yapar.")
    chosen_models = args.models or names
    if set(chosen_models) - set(names):
        sys.exit(f"[HATA] Bilinmeyen model: {set(chosen_models) - set(names)}. Seçenekler: {names}")
    if args.restart and not args.allow_partial:
        sys.exit("[DUR] --restart yalnız kesit denemesinde kullanılır; gerçek eğitim kaydı silinmez.")

    folder = "08_final" + ("_sample" if args.allow_partial else "")
    out = lambda name: os.path.join("results", folder, name)
    interim = os.path.join("data", "interim", folder)
    ckpt_dir = os.path.join(interim, "checkpoints") if args.allow_partial else "artifacts/checkpoints"
    manifest_path = out("checkpoint_manifest.json") if args.allow_partial else "artifacts/checkpoint_manifest.json"
    figure_stem = out("F4_learning_curves") if args.allow_partial else "figures/F4_learning_curves"
    resume_path = lambda name, seed: os.path.join(interim, f"{name}_seed{seed}.resume.pt")
    if args.restart:
        for path in (out("final_state.json"), manifest_path, *(resume_path(n, s) for n in names for s in seeds)):
            if os.path.exists(path):
                os.remove(path)
    if os.path.exists(manifest_path):
        sys.exit(f"[DUR] {manifest_path} var: modeller kilitlenmiş, yeni eğitim yapılmaz (protokol Bölüm 08).")
    for path in (out("training_logs"), interim, ckpt_dir):
        os.makedirs(path, exist_ok=True)

    man, bp = read_json(os.path.join(args.preprocess_dir, "preprocess_manifest.json")), read_json(args.best_params)
    features = read_json(os.path.join(args.artifacts, "feature_order.json"))
    check_inputs(man, features, read_json(os.path.join(args.artifacts, "label_encoder.json")), classes,
                 args.allow_partial)
    if bp["partial"] or bp["test_read"] or list(bp["models"]) != names:
        sys.exit(f"[DUR] {args.best_params} tam aramanın dondurulmuş dört modelini içermiyor.")
    if not args.allow_partial and (bp["preprocess_run_id"], bp["split_hash"]) != (man["run_id"], man["split_hash"]):
        sys.exit("[DUR] best_params.json başka bir ön işleme ya da split ile üretilmiş.")
    n_feat, path = len(features), {s: man["files"][f"{s}.parquet"]["path"] for s in SETS}
    gpu_name = torch.cuda.get_device_name(0) if args.device == "cuda" else None
    print(f"      tamam; cihaz: {gpu_name or 'CPU'} {lap()}")

    # ---------------- 2. Veri ve devam kaydı ----------------
    print("[2/4] Train ve validation yükleniyor...")
    data = {}
    for s in SETS:
        (X, y), _ = load_rows(pq, path[s], features, np.arange(man["n_rows"][s]))
        if len(y) != man["n_rows"][s] or len(np.unique(y)) != k:
            sys.exit(f"[DUR] {s}: satır sayısı Aşama 05'ten farklı ya da eksik sınıf var.")
        if s == "train":
            tc = ft["train_curve"]
            idx = stratified_indices(y, round(len(y) * tc["fraction"]), k, np.random.default_rng(tc["seed"]))
            data["curve"] = torch.from_numpy(X[idx]).to(device), torch.from_numpy(y[idx])
        data[s] = torch.from_numpy(X).to(device), torch.from_numpy(y)      # X GPU'da kalır (train yaklaşık 400 MB)
        del X, y
    data["train"] = data["train"][0], data["train"][1].to(device)          # diğer etiketler metrik için CPU'da
    settings = json.loads(json.dumps({
        "final_training": ft, "seeds": seeds, "models": names, "features": features, "device": args.device,
        "best_params": bp["models"], "best_params_hash": json_hash(bp), "search_run_id": bp["search_run_id"],
        "preprocess_run_id": man["run_id"], "preprocess_params_sha256": man["params_sha256"],
        "split_hash": man["split_hash"], "n_rows": {s: len(data[s][1]) for s in data}}))
    now = datetime.now(timezone.utc)
    if os.path.exists(out("final_state.json")):
        state = read_json(out("final_state.json"))
        if state["settings"] != settings:
            changed = [key for key in settings if state["settings"].get(key) != settings[key]]
            sys.exit(f"[DUR] Ayar ya da veri eğitim başladığından beri değişmiş: {changed}. Devam edilemez.")
        print(f"      önceki kayıt bulundu: {len(state['runs'])} eğitim bitmiş; kaldığı yerden devam ediliyor")
    else:
        state = {"run_id": now.strftime("final_%Y%m%dT%H%M%SZ"), "created_at_utc": now.isoformat(timespec="seconds"),
                 "partial": man["partial"], "test_read": False, "settings": settings, "sessions": [], "runs": [],
                 "failures": []}
    blocked = [f"{f['model']} seed {f['seed']}" for f in state["failures"] if f["status"] == "non_finite"]
    if blocked:
        sys.exit(f"[DUR] NaN/Inf ile başarısız eğitim var: {blocked}. Danışman kararı gerekir.")
    commit = git("rev-parse", "HEAD")
    state["sessions"].append({
        "started_at_utc": now.isoformat(timespec="seconds"), "git_commit": commit,
        "git_dirty_tracked": bool(git("status", "--porcelain", "--untracked-files=no")),
        "config_sha256": hashlib.sha256(cfg_bytes).hexdigest(), "gpu": gpu_name, "hardware": hardware(),
        "versions": {"python": platform.python_version(), "numpy": np.__version__, "torch": torch.__version__,
                     "cuda": torch.version.cuda}})
    save_state(state, out("final_state.json"))
    runs, settings_hash = state["runs"], json_hash(settings)
    print("      " + ", ".join(f"{s} {len(data[s][1]):,}" for s in SETS) + f" satır {lap()}")

    # ---------------- 3. Eğitimler ----------------
    total = len(names) * len(seeds)
    print(f"[3/4] {total} final eğitim (durdurmak için Ctrl+C; son biten epoch kayıtlıdır)...")
    keep_awake()
    out_of_time = lambda: args.hours is not None and time.time() - t0 > args.hours * 3600

    def run(name, seed):
        """Bir eğitimi bitirir ve kaydeder. Süre dolduysa False döner."""
        label, params = f"      {name} seed {seed}", bp["models"][name]
        show = lambda text: print(f"\r{label}: {text}".ljust(110), end="", flush=True)
        try:
            result = train_one(name, params, seed, data, n_feat, k, ft, device, resume_path(name, seed),
                               f"{settings_hash}|{name}|{seed}", out_of_time, show)
        except (FloatingPointError, torch.cuda.OutOfMemoryError) as e:
            status = "non_finite" if isinstance(e, FloatingPointError) else "oom"
            state["failures"].append({"model": name, "seed": seed, "status": status, "error": str(e)[:200],
                                      "at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds")})
            save_state(state, out("final_state.json"))
            sys.exit(f"\n[DUR] {name} seed {seed}: {status}. Kayda geçti. "
                     + ("Danışman kararı gerekir." if status == "non_finite" else
                        "GPU kullanan diğer programları kapatıp aynı komutu yeniden çalıştır."))
        if result is None:
            return False
        best, ckpt = result["best"], os.path.join(ckpt_dir, f"{name}_seed{seed}.pt").replace("\\", "/")
        save_torch({"model": name, "config": params["config"], "training": params["training"], "seed": seed,
                    "n_features": n_feat, "n_classes": k, "classes": classes, "features": features,
                    "best_epoch": best["epoch"], "run_id": state["run_id"], "split_hash": man["split_hash"],
                    "preprocess_params_sha256": man["params_sha256"], "state_dict": best["state_dict"]}, ckpt)
        metrics = checkpoint_metrics(ckpt, data, classes, ft["eval_batch_size"], device)
        if abs(metrics["val_macro_f1"] - best["val_macro_f1"]) > 1e-4:
            sys.exit(f"\n[DUR] {name} seed {seed}: kaydedilen checkpoint eğitimdeki skoru vermiyor "
                     f"({metrics['val_macro_f1']} / {best['val_macro_f1']:.6f}).")
        runs.append({"model": name, "seed": seed, "trial_id": params["trial_id"], "n_params": params["n_params"],
                     "best_epoch": best["epoch"], "epochs_run": len(result["epochs"]),
                     "stopped_by": result["stopped_by"], **metrics,
                     "duration_s": result["epochs"][-1]["elapsed_s"], "resumes": result["resumes"], "checkpoint": ckpt,
                     "sha256": sha256_file(ckpt), "git_commit": commit,
                     "finished_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                     "epochs": result["epochs"]})
        save_state(state, out("final_state.json"))
        os.remove(resume_path(name, seed))
        export_tables(runs, out)
        r = runs[-1]
        print(f"\r{label}: val Macro-F1 {r['val_macro_f1']:.4f}, train {r['train_macro_f1']:.4f}, en iyi epoch "
              f"{r['best_epoch']}/{r['epochs_run']}, {r['duration_s'] / 60:.1f} dk | biten {len(runs)}/{total}".ljust(110))
        gc.collect()
        if args.device == "cuda":
            torch.cuda.empty_cache()
        return True

    try:
        for name in chosen_models:
            for seed in seeds:
                if any(r["model"] == name and r["seed"] == seed for r in runs):
                    continue
                if not run(name, seed):
                    print(f"\n[ARA] {args.hours} saat doldu; {len(runs)}/{total} eğitim bitti. Aynı komutla devam eder.")
                    return
    except KeyboardInterrupt:
        print(f"\n[ARA] Durduruldu; {len(runs)}/{total} eğitim bitti. Aynı komut son biten epoch'tan devam eder.")
        return

    # ---------------- 4. Seçim, rapor ve model kilidi ----------------
    if len(runs) < total:
        print(f"[ARA] Seçilen modeller bitti ({len(runs)}/{total}). Seçim ve kilit yirmisi bitince yapılır."
              if not args.allow_partial else f"[ARA] Seçilen modeller bitti ({len(runs)}/{total}).")
        return
    print("[4/4] Checkpoint kontrolü, seçim, figür ve rapor...")
    runs.sort(key=lambda r: (names.index(r["model"]), r["seed"]))
    if not export_tables(runs, out):
        sys.exit("[DUR] CSV güncellenemedi. Açık olduğu programı kapatıp aynı komutu yeniden çalıştır.")
    changed = [r["checkpoint"] for r in runs if not os.path.exists(r["checkpoint"])
               or sha256_file(r["checkpoint"]) != r["sha256"]]
    if changed:
        sys.exit(f"[DUR] Kayıp ya da değişmiş checkpoint: {changed}")
    families, agent = select(runs, names)
    draw_figure(runs, names, figure_stem)
    md = lambda d: d.to_markdown(index=False)
    commits = sorted({s["git_commit"] or "?" for s in state["sessions"]})
    dirty = any(s["git_dirty_tracked"] for s in state["sessions"])
    short = pd.DataFrame(runs)[["model", "seed", "best_epoch", "epochs_run", "stopped_by", "val_macro_f1", "val_loss",
                                "val_accuracy", "train_macro_f1", "train_loss", "resumes"]]
    per_class = pd.DataFrame([{"class": c["class"], "model": r["model"], "f1": c["f1"]}
                              for r in runs for c in r["val_per_class"]])
    per_class = per_class.pivot_table(index="class", columns="model", values="f1", aggfunc="mean")
    per_class = per_class.loc[classes, names].round(4).reset_index()
    lines = [
        "# Final eğitim raporu (Aşama 08)" + (" — KESİT DENEMESİ" if man["partial"] else ""), "",
        f"- Run ID: `{state['run_id']}` | Git commit: {', '.join(f'`{c}`' for c in commits)} | "
        f"Commit edilmemiş değişiklik: {'VAR' if dirty else 'yok'}",
        f"- Ön işleme: `{man['run_id']}` | Split hash: `{man['split_hash']}` | Arama: `{bp['search_run_id']}`",
        f"- Seed'ler: {seeds} | En çok {ft['max_epochs']} epoch, patience {ft['patience']}",
        f"- Cihaz: {gpu_name or 'CPU'} | PyTorch {torch.__version__} | Oturum sayısı: {len(state['sessions'])}",
        f"- Veri: train {len(data['train'][1]):,}, validation {len(data['val'][1]):,} satır; test okunmadı",
        f"- Toplam eğitim süresi: {sum(r['duration_s'] for r in runs) / 3600:,.2f} saat | "
        f"Başarısız girişim: {len(state['failures'])}", "",
        "## Model aileleri (validation)", "", md(pd.DataFrame(families)), "",
        f"Seçilen aile: **{families[0]['model']}**. Kural: beş validation Macro-F1'in ortalaması; eşitlikte az parametre, "
        "sonra alfabetik ad.", "",
        f"Ajan checkpoint'i: `{agent['checkpoint']}` (seed {agent['seed']}, validation Macro-F1 "
        f"{agent['val_macro_f1']:.6f}). Kural: seçilen ailenin medyan seed'i.", "",
        f"SHA-256: `{agent['sha256']}`", "",
        "## Eğitimler", "", md(short), "",
        "resumes: eğitimin duraklatılıp kayıttan devam etme sayısı. Train ve validation metrikleri kaydedilen "
        "checkpoint'ten, inference modunda hesaplandı.", "",
        "## Sınıf bazında validation F1 (seed ortalaması)", "", md(per_class), "",
        "Early stopping ve seçim validation ile yapıldığı için bu skorlar iyimserdir; test başarımı değildir.",
    ]
    with open(out("final_report.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    # En son yazılır: varlığı modellerin kilitlendiğini gösterir
    write_json({
        "run_id": state["run_id"], "locked_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "git_commit": commit, "partial": man["partial"], "test_read": False, "search_run_id": bp["search_run_id"],
        "preprocess_run_id": man["run_id"], "preprocess_params_sha256": man["params_sha256"],
        "split_hash": man["split_hash"], "seeds": seeds,
        "selection_rule": "family: mean val_macro_f1 over seeds, then fewer params, then name; "
                          "agent checkpoint: median val_macro_f1 seed of that family, then smaller seed",
        "families": families,
        "agent_checkpoint": {key: agent[key] for key in ("model", "seed", "val_macro_f1", "checkpoint", "sha256")},
        "checkpoints": [{key: r[key] for key in ("model", "seed", "trial_id", "best_epoch", "val_macro_f1", "checkpoint",
                                                 "sha256")} for r in runs]}, manifest_path)
    print(f"[OK] Rapor: {out('final_report.md')} | kilit: {manifest_path} {lap()}")


if __name__ == "__main__":
    main()
