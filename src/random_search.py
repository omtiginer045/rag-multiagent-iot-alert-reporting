"""
Aşama 07 - Random Search ve hiperparametre seçimi (protokol Bölüm 07)

Girdi : Aşama 05 çıktıları (data/processed_v2/train.parquet ve val.parquet). Test seti OKUNMAZ.
Ayar  : configs/protocol.yaml -> random_search; arama uzayı configs/search_space.yaml.

Kullanım:
    # 1) 100k kesit denemesi (küçültülmüş bütçe)
    python src/random_search.py --preprocess-dir results/05_preprocess_v2_sample --artifacts artifacts/preprocess_v2_sample --allow-partial
    # 2) Tam arama; istenirse tek model ya da süre sınırıyla parça parça
    python src/random_search.py
    python src/random_search.py --models DNN
    python src/random_search.py --hours 10

DURDURUP DEVAM ETME: Her biten deneme hemen kaydedilir. Ctrl+C ya da kapanmadan sonra AYNI komut kaldığı yerden
devam eder; yalnız yarım kalan deneme baştan eğitilir.

Akış (her model için):
  1. Aday listesi baştan, sonuç görülmeden üretilir (en çok 150 çekim). Tekrar eden ya da parametre sınırını aşan
     aday eğitilmez, "invalid" olarak kaydedilir.
  2. Adaylar sırayla, sıfırdan, eğitim seed'i 123 ile eğitilir; 100 geçerli denemeye ulaşınca durulur.
     Her epoch sonunda Macro-F1 bütün tuning validation satırlarından hesaplanır; early stopping buna göredir.
     NaN/Inf, bellek hatası ve süre aşımı başarısız sayılır, skoru boş bırakılır ve kaydedilir.
     Süre sınırına epoch sonunda bakılır.
  3. En iyi 5 aday iki ek seed (124, 125) ile yeniden eğitilir.
  4. Bu 15 eğitimin en iyi epoch ağırlıkları BÜTÜN validation'da değerlendirilir.
  5. Seçim: üç eğitimin ortalama validation Macro-F1'i; eşitlikte az parametre, sonra küçük trial_id.
     Üç eğitiminden biri başarısız olan aday seçilemez.
Dört model de bitince configs/best_params.json yazılır. Bu dosya varken betik yeni arama YAPMAZ.

Arama verisi: train'in ve validation'ın sınıf oranları korunan sabit alt örneği (danışman onayı, 2026-12-23).

Çıktılar (results/07_search/): search_state.json (devam kaydı), search_trials.csv, epoch_log.csv, candidates.json,
search_report.md; figures/F3_random_search.png ve .pdf. Checkpoint'ler Git dışında: data/interim/07_search/.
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
from smoke_test import SETS, check_inputs, load_rows, stratified_indices
from split_data import git, hardware, sha256_file

FAILED = ("non_finite", "oom", "timeout")          # eğitildi ama geçerli skor üretmedi
CSV_COLUMNS = ["model", "trial_id", "phase", "seed", "hyperparameters", "n_params", "status", "error", "best_epoch",
               "epochs_run", "stopped_by", "val_macro_f1", "val_loss", "val_macro_f1_full", "val_loss_full",
               "duration_s", "git_commit", "finished_at_utc"]


class TrialTimeout(Exception):
    pass


# ----------------------------------------------------------------------------- arama uzayı
def check_space(node, where="search_space"):
    """Bütün değerler sonlu ve açık olmalı (protokol: null, auto, unlimited, NaN/Inf yasak)."""
    if isinstance(node, (dict, list)):
        if not node:
            sys.exit(f"[HATA] Boş arama alanı: {where}")
        items = node.items() if isinstance(node, dict) else enumerate(node)
        for key, value in items:
            check_space(value, f"{where}.{key}")
    elif isinstance(node, str):
        if node not in ("relu", "gelu", "elu"):
            sys.exit(f"[HATA] Beklenmeyen metin değeri: {where} = {node}")
    elif not isinstance(node, (bool, int, float)) or not np.isfinite(node):
        sys.exit(f"[HATA] Sonlu olmayan ya da boş değer: {where} = {node}")


def draw_config(name, space, rng):
    """Bir aday çeker. Yalnız ilgili mimarinin parametreleri bulunur."""
    pick = lambda values: values[int(rng.integers(len(values)))]
    c, s = space["common"], space[name]
    low, high = c["learning_rate"]["log_uniform"]
    lr = float(f"{10 ** rng.uniform(np.log10(low), np.log10(high)):.6g}")
    train = {"learning_rate": min(max(lr, low), high), "batch_size": pick(c["batch_size"]), "l2": pick(c["l2"]),
             "clipnorm": pick(c["clipnorm"])}
    model = {k: pick(c[k]) for k in ("activation", "batch_norm", "dropout")}
    if name == "DNN":
        model["units"] = [pick(s["units"]) for _ in range(pick(s["n_layers"]))]
    elif name == "1D-CNN":
        model["filters"] = [pick(s["filters"]) for _ in range(pick(s["n_blocks"]))]
        model.update(kernel=pick(s["kernel"]), dense=pick(s["dense"]))
    else:
        model.update({k: pick(s[k]) for k in ("layers", "units", "dense")})
    return {"model": model, "train": train}


def make_candidates(names, space, rs, n_feat, k):
    """Her model için en çok max_draws_per_model aday. trial_id çekim sırasıdır."""
    from models import build_model, count_parameters
    result = {}
    for i, name in enumerate(names):
        rng, seen, rows = np.random.default_rng([rs["seed"], i]), set(), []
        for trial_id in range(1, rs["max_draws_per_model"] + 1):
            hp = draw_config(name, space, rng)
            key = json.dumps(hp, sort_keys=True)
            n_params = count_parameters(build_model(name, hp["model"], n_feat, k))
            reject = ""
            if key in seen:
                reject = "aynı konfigürasyon daha önce çekildi"
            elif n_params > rs["max_trainable_params"]:
                reject = f"{n_params:,} parametre sınırı aşıyor"
            seen.add(key)
            rows.append({"trial_id": trial_id, "hyperparameters": hp, "n_params": n_params, "reject": reject})
        result[name] = rows
    return result


# ----------------------------------------------------------------------------- sıradaki iş ve seçim
def first_runs(name, runs, rs, status="ok"):
    return [r for r in runs if r["model"] == name and r["seed"] == rs["seed"] and r["status"] == status]


def top_trials(name, runs, rs):
    """İlk taramanın en iyi adayları: tuning validation Macro-F1; eşitlikte az parametre, sonra trial_id."""
    ranked = sorted(first_runs(name, runs, rs), key=lambda r: (-r["val_macro_f1"], r["n_params"], r["trial_id"]))
    return ranked[:rs["rerun_top_k"]]


def next_task(name, candidates, runs, rs):
    """Kayıtlara bakarak bu modelin sıradaki işini döner; iş kalmadıysa None. Devam etme mantığı yalnız buradadır."""
    seen = {(r["trial_id"], r["seed"]) for r in runs if r["model"] == name}
    by_id = {c["trial_id"]: c for c in candidates[name]}
    if len(first_runs(name, runs, rs)) < rs["valid_trials_per_model"]:
        for c in candidates[name]:
            if (c["trial_id"], rs["seed"]) not in seen:
                return "train", c, rs["seed"]
    top_ids = [r["trial_id"] for r in top_trials(name, runs, rs)]
    for trial_id in top_ids:
        for seed in rs["rerun_seeds"]:
            if (trial_id, seed) not in seen:
                return "train", by_id[trial_id], seed
    for r in runs:
        if r["model"] == name and r["trial_id"] in top_ids and r["status"] == "ok" and r["val_macro_f1_full"] is None:
            return "full", r, None
    return None


def rank_finalists(name, runs, rs):
    """En iyi adayların üç eğitiminin bütün validation'daki ortalaması; sıralama seçim kuralına göredir."""
    need, rows = 1 + len(rs["rerun_seeds"]), []
    for t in top_trials(name, runs, rs):
        group = [r for r in runs if r["model"] == name and r["trial_id"] == t["trial_id"] and r["status"] == "ok"]
        scores = [r["val_macro_f1_full"] for r in group]
        rows.append({"model": name, "trial_id": t["trial_id"], "n_params": t["n_params"], "ok_runs": len(group),
                     "eligible": len(group) == need, "mean_val_macro_f1": float(np.mean(scores)),
                     "sd_val_macro_f1": float(np.std(scores, ddof=1)) if len(scores) > 1 else None,
                     "best_epochs": [r["best_epoch"] for r in group]})
    return sorted(rows, key=lambda r: (not r["eligible"], -r["mean_val_macro_f1"], r["n_params"], r["trial_id"]))


# ----------------------------------------------------------------------------- eğitim
def run_trial(name, hp, seed, data, n_feat, k, rs, device, epochs, progress):
    """Bir adayı sıfırdan eğitir; en iyi epoch'un skorunu ve ağırlıklarını döner. Epoch kayıtları epochs listesine yazılır."""
    import torch
    from models import build_model
    from training import evaluate, make_optimizer, predict_logits, set_seed, train_epoch
    (Xt, yt), (Xv, yv) = data["train"], data["val"]
    limit, t0, tr = rs["trial_timeout_h"] * 3600, time.perf_counter(), hp["train"]
    set_seed(seed)
    model = build_model(name, hp["model"], n_feat, k).to(device)
    optimizer = make_optimizer(model, tr["learning_rate"], tr["l2"])
    generator = torch.Generator().manual_seed(seed)
    best, stopped_by = None, "max_epochs"
    for epoch in range(1, rs["max_epochs"] + 1):
        train_loss, max_norm = train_epoch(model, name, Xt, yt, optimizer, tr["batch_size"], tr["clipnorm"],
                                           generator, device)
        val = evaluate(predict_logits(model, name, Xv, rs["eval_batch_size"], device), yv, k)
        elapsed = time.perf_counter() - t0
        if not np.isfinite([val["loss"], val["macro_f1"]]).all():
            raise FloatingPointError(f"epoch {epoch}: validation loss ya da Macro-F1 sonlu değil")
        epochs.append({"epoch": epoch, "train_loss": round(train_loss, 6), "val_loss": round(val["loss"], 6),
                       "val_macro_f1": round(val["macro_f1"], 6), "max_grad_norm": round(max_norm, 4),
                       "elapsed_s": round(elapsed, 1)})
        if best is None or val["macro_f1"] > best["val_macro_f1"]:
            best = {"best_epoch": epoch, "val_macro_f1": val["macro_f1"], "val_loss": val["loss"],
                    "state_dict": {n: v.detach().cpu().clone() for n, v in model.state_dict().items()}}
        progress(f"epoch {epoch}, Macro-F1 {val['macro_f1']:.4f} (en iyi {best['val_macro_f1']:.4f}), "
                 f"{elapsed / 60:.1f} dk")
        if elapsed > limit:
            raise TrialTimeout(f"{elapsed / 3600:.2f} saat > {rs['trial_timeout_h']} saat (epoch {epoch})")
        if epoch - best["best_epoch"] >= rs["patience"]:
            stopped_by = "patience"
            break
    return best, stopped_by


# ----------------------------------------------------------------------------- kayıt
def save_state(state, path):
    """Önce geçici dosyaya yazar, sonra değiştirir: kapanma anında eski kayıt bozulmaz."""
    write_json(state, path + ".tmp")
    for _ in range(60):
        try:
            os.replace(path + ".tmp", path)
            return
        except PermissionError:
            print(f"\n[UYARI] {path} başka bir programda açık; kapatılması bekleniyor...")
            time.sleep(5)
    sys.exit(f"[DUR] {path} yazılamadı. Son kayıt {path}.tmp dosyasında; o dosyayı silme.")


def export_tables(state, names, out):
    """search_trials.csv ve epoch_log.csv. Dosya Excel'de açıksa uyarır ve False döner; asıl kayıt search_state.json'dadır."""
    runs = sorted(state["runs"], key=lambda r: (names.index(r["model"]), r["trial_id"], r["seed"]))
    flat = lambda hp: json.dumps({**hp["model"], **hp["train"]})
    trials = pd.DataFrame([{**r, "hyperparameters": flat(r["hyperparameters"])} for r in runs], columns=CSV_COLUMNS)
    log = pd.DataFrame([{"model": r["model"], "trial_id": r["trial_id"], "seed": r["seed"], **e}
                        for r in runs for e in r["epochs"]])
    ok = True
    for table, name in ((trials, "search_trials.csv"), (log, "epoch_log.csv")):
        try:
            table.to_csv(out(name), index=False)
        except PermissionError:
            print(f"\n[UYARI] {out(name)} açık olduğu için güncellenemedi (Excel'i kapat). Arama sürüyor.")
            ok = False
    return ok


def keep_awake():
    """Windows'un arama sırasında uykuya geçmesini engeller (ekran kapanabilir). Kapak kapatmayı engellemez."""
    if platform.system() == "Windows":
        import ctypes
        ctypes.windll.kernel32.SetThreadExecutionState(ctypes.c_uint(0x80000001))   # CONTINUOUS | SYSTEM_REQUIRED


# ----------------------------------------------------------------------------- figür
def draw_figure(runs, names, best, rs, stem):
    """F3: deneme sırası -> tuning validation Macro-F1. Başarısız denemeler skorsuz olarak altta işaretlenir."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D
    from matplotlib.ticker import MaxNLocator
    blue, orange, ink, muted, grid = "#257de0", "#f47230", "#191919", "#666666", "#e7e7e7"
    plt.rcParams.update({"font.size": 9, "text.color": ink, "axes.labelcolor": muted, "xtick.color": muted,
                         "ytick.color": muted, "axes.edgecolor": grid, "pdf.fonttype": 42})
    fig, axes = plt.subplots(2, 2, figsize=(7, 5), sharex=True, sharey=True)
    for ax, name in zip(axes.flat, names):
        done = first_runs(name, runs, rs)
        failed = [r["trial_id"] for status in FAILED for r in first_runs(name, runs, rs, status)]
        chosen = next(r for r in done if r["trial_id"] == best[name]["trial_id"])
        ax.scatter([r["trial_id"] for r in done], [r["val_macro_f1"] for r in done], s=24, color=blue,
                   edgecolor="white", linewidth=0.5, zorder=3)
        ax.scatter(failed, [-0.06] * len(failed), s=20, marker="x", color=muted, linewidth=1, zorder=3)
        ax.scatter([chosen["trial_id"]], [chosen["val_macro_f1"]], s=64, marker="D", color=orange,
                   edgecolor="white", linewidth=1, zorder=4)
        ax.set_title(f"{name} (selected: trial {chosen['trial_id']})", loc="left", fontsize=9, color=ink)
        ax.set_ylim(-0.1, 1)                       # 0'ın altı yalnız skorsuz (başarısız) denemeler için
        ax.set_yticks([0, 0.2, 0.4, 0.6, 0.8, 1.0])
        ax.xaxis.set_major_locator(MaxNLocator(integer=True))
        ax.grid(axis="y", color=grid, linewidth=0.6)
        ax.set_axisbelow(True)
        ax.spines[["top", "right", "left"]].set_visible(False)
        ax.tick_params(length=0)
    mark = lambda marker, color, size, label: Line2D([], [], linestyle="none", marker=marker, color=color,
                                                     markersize=size, label=label)
    fig.legend(handles=[mark("o", blue, 5, "Completed trial"), mark("D", orange, 6, "Selected configuration"),
                        mark("x", muted, 5, "Failed trial (no score)")],
               loc="upper center", ncol=3, frameon=False, bbox_to_anchor=(0.5, 1.0))
    fig.supxlabel("Trial", fontsize=9, color=muted)
    fig.supylabel("Validation Macro-F1 (tuning subset)", fontsize=9, color=muted)
    fig.tight_layout(rect=(0, 0, 1, 0.95))
    os.makedirs(os.path.dirname(stem), exist_ok=True)
    fig.savefig(stem + ".png", dpi=400, bbox_inches="tight")
    fig.savefig(stem + ".pdf", bbox_inches="tight")
    plt.close(fig)


# ----------------------------------------------------------------------------- ana akış
def main():
    ap = argparse.ArgumentParser(description="Aşama 07: Random Search ve hiperparametre seçimi (kaldığı yerden devam eder).")
    ap.add_argument("--config", default="configs/protocol.yaml")
    ap.add_argument("--preprocess-dir", default="results/05_preprocess_v2")
    ap.add_argument("--artifacts", default="artifacts/preprocess_v2", help="Aşama 05 nesnelerinin klasörü.")
    ap.add_argument("--models", nargs="+", default=None, help="Yalnız bu modeller (örn. DNN GRU). Varsayılan: dördü.")
    ap.add_argument("--hours", type=float, default=None, help="Bu süreden sonra yeni eğitim başlatma, kaydedip çık.")
    ap.add_argument("--device", default="cuda", choices=["cuda", "cpu"])
    ap.add_argument("--allow-partial", action="store_true", help="Kesit verisinde küçültülmüş bütçeyle dene.")
    ap.add_argument("--restart", action="store_true", help="Yalnız kesit denemesinde: eski deneme kaydını silip baştan başla.")
    ap.add_argument("--accept-shortfall", action="store_true",
                    help="100 geçerli denemeye ulaşılamadıysa yine de seçim yap (yalnız danışman kararından sonra).")
    args = ap.parse_args()
    t0 = time.time()
    lap = lambda: f"({(time.time() - t0) / 60:,.0f} dk)"

    # ---------------- 1. Kontroller ----------------
    print("[1/4] Paket, ayar ve girdi kontrolleri...")
    missing = [p for p in ("pyarrow", "tabulate", "sklearn", "torch", "matplotlib") if importlib.util.find_spec(p) is None]
    if missing:
        sys.exit(f"[HATA] Eksik paket: {missing}. Komutu .venv\\Scripts\\python ile çalıştır.")
    import pyarrow.parquet as pq
    from training import evaluate, predict_logits
    import torch
    from models import build_model

    if args.device == "cuda" and not torch.cuda.is_available():
        sys.exit("[HATA] GPU görünmüyor. Sürücüyü kontrol et.")
    device = torch.device(args.device)
    with open(args.config, "rb") as f:
        cfg_bytes = f.read()
    cfg = yaml.safe_load(cfg_bytes.decode("utf-8"))
    names, classes = cfg["models"], list(cfg["dataset"]["classes"])
    k, rs = len(classes), dict(cfg["random_search"])
    sample_budget = rs.pop("sample_run")
    if args.allow_partial:
        rs.update(sample_budget)
    if rs["monitor"] != "val_macro_f1":
        sys.exit("[HATA] Bu betik yalnız val_macro_f1 ile seçim yapar.")
    chosen_models = args.models or names
    if set(chosen_models) - set(names):
        sys.exit(f"[HATA] Bilinmeyen model: {set(chosen_models) - set(names)}. Seçenekler: {names}")
    if args.restart and not args.allow_partial:
        sys.exit("[DUR] --restart yalnız kesit denemesinde kullanılır; gerçek arama kaydı silinmez.")
    with open(rs["search_space"], encoding="utf-8") as f:
        space = yaml.safe_load(f)
    check_space(space)

    folder = "07_search" + ("_sample" if args.allow_partial else "")
    out = lambda name: os.path.join("results", folder, name)
    ckpt_dir = os.path.join("data", "interim", folder)
    best_path = out("best_params.json") if args.allow_partial else "configs/best_params.json"
    figure_stem = out("F3_random_search") if args.allow_partial else "figures/F3_random_search"
    if args.restart:
        for path in (out("search_state.json"), best_path):
            if os.path.exists(path):
                os.remove(path)
    if os.path.exists(best_path):
        sys.exit(f"[DUR] {best_path} var: seçim dondurulmuş, yeni arama yapılmaz (protokol Bölüm 07).")
    os.makedirs(os.path.join("results", folder), exist_ok=True)
    os.makedirs(ckpt_dir, exist_ok=True)

    man = read_json(os.path.join(args.preprocess_dir, "preprocess_manifest.json"))
    features = read_json(os.path.join(args.artifacts, "feature_order.json"))
    check_inputs(man, features, read_json(os.path.join(args.artifacts, "label_encoder.json")), classes,
                 args.allow_partial)
    n_feat, path = len(features), {s: man["files"][f"{s}.parquet"]["path"] for s in SETS}
    gpu_name = torch.cuda.get_device_name(0) if args.device == "cuda" else None
    print(f"      tamam; cihaz: {gpu_name or 'CPU'} {lap()}")

    # ---------------- 2. Arama verisi, adaylar, devam kaydı ----------------
    print("[2/4] Arama verisi ve aday listesi...")
    td = rs["tuning_data"]
    rng, digest, data, counts = np.random.default_rng(td["seed"]), hashlib.sha256(), {}, {}
    for s in SETS:
        y_all = pq.read_table(path[s], columns=["y"]).column(0).to_numpy()
        if len(y_all) != man["n_rows"][s]:
            sys.exit(f"[DUR] {s} satır sayısı Aşama 05 manifestinden farklı.")
        idx = stratified_indices(y_all, round(len(y_all) * td[f"{s}_fraction"]), k, rng)
        (X, y), _ = load_rows(pq, path[s], features, idx)
        if not np.array_equal(y, y_all[idx]):
            sys.exit(f"[DUR] İç kontrol: {s} alt örneğinin etiketleri yanlış satırlardan geldi.")
        for array in (idx.astype(np.int64), X, y):
            digest.update(array.tobytes())
        counts[s] = dict(zip(classes, np.bincount(y, minlength=k).tolist()))
        data[s] = torch.from_numpy(X).to(device), torch.from_numpy(y)      # X GPU'da kalır (en çok birkaç yüz MB)
        del y_all, X, y
    data["train"] = data["train"][0], data["train"][1].to(device)          # val etiketleri metrik için CPU'da
    candidates = make_candidates(names, space, rs, n_feat, k)
    settings = json.loads(json.dumps({
        "random_search": rs, "search_space": space, "models": names, "features": features,
        "preprocess_run_id": man["run_id"], "preprocess_params_sha256": man["params_sha256"],
        "split_hash": man["split_hash"], "tuning_class_counts": counts, "tuning_data_sha256": digest.hexdigest(),
        "candidates_sha256": hashlib.sha256(json.dumps(candidates, sort_keys=True).encode()).hexdigest()}))
    now = datetime.now(timezone.utc)
    if os.path.exists(out("search_state.json")):
        state = read_json(out("search_state.json"))
        if state["settings"] != settings:
            changed = [key for key in settings if state["settings"].get(key) != settings[key]]
            sys.exit(f"[DUR] Ayar ya da veri arama başladığından beri değişmiş: {changed}. Aynı aramaya devam edilemez.")
        print(f"      önceki kayıt bulundu: {len(state['runs'])} deneme; kaldığı yerden devam ediliyor")
    else:
        state = {"run_id": now.strftime("search_%Y%m%dT%H%M%SZ"), "created_at_utc": now.isoformat(timespec="seconds"),
                 "partial": man["partial"], "test_read": False, "settings": settings, "sessions": [], "runs": []}
        write_json(candidates, out("candidates.json"))
    commit = git("rev-parse", "HEAD")
    state["sessions"].append({
        "started_at_utc": now.isoformat(timespec="seconds"), "git_commit": commit,
        "git_dirty_tracked": bool(git("status", "--porcelain", "--untracked-files=no")),
        "config_sha256": hashlib.sha256(cfg_bytes).hexdigest(), "device": args.device, "gpu": gpu_name,
        "hardware": hardware(), "versions": {"python": platform.python_version(), "numpy": np.__version__,
                                             "torch": torch.__version__, "cuda": torch.version.cuda}})
    save_state(state, out("search_state.json"))
    runs = state["runs"]
    print(f"      arama verisi: train {len(data['train'][1]):,}, val {len(data['val'][1]):,} satır {lap()}")

    # ---------------- 3. Denemeler ----------------
    print("[3/4] Denemeler (durdurmak için Ctrl+C; biten denemeler kayıtlıdır)...")
    keep_awake()
    ckpt = lambda name, trial_id, seed: os.path.join(ckpt_dir, f"{name}_t{trial_id:03d}_s{seed}.pt")
    full_val = None

    def train_task(name, cand, seed):
        hp = cand["hyperparameters"]
        record = {"model": name, "trial_id": cand["trial_id"], "phase": "search" if seed == rs["seed"] else "rerun",
                  "seed": seed, "hyperparameters": hp, "n_params": cand["n_params"], "status": "ok", "error": "",
                  "best_epoch": None, "epochs_run": 0, "stopped_by": "", "val_macro_f1": None, "val_loss": None,
                  "val_macro_f1_full": None, "val_loss_full": None, "duration_s": 0.0, "git_commit": commit,
                  "finished_at_utc": "", "epochs": []}
        label, t1 = f"      {name} deneme {cand['trial_id']:>3} (seed {seed})", time.perf_counter()
        if cand["reject"]:
            record.update(status="invalid", error=cand["reject"])
        else:
            try:
                best, stopped_by = run_trial(name, hp, seed, data, n_feat, k, rs, device, record["epochs"],
                                             lambda text: print(f"\r{label}: {text}".ljust(110), end="", flush=True))
                torch.save({"model": name, "config": hp["model"], "training": hp["train"], "seed": seed,
                            "n_features": n_feat, "n_classes": k, "best_epoch": best["best_epoch"],
                            "state_dict": best["state_dict"]}, ckpt(name, cand["trial_id"], seed))
                record.update(best_epoch=best["best_epoch"], stopped_by=stopped_by,
                              val_macro_f1=round(best["val_macro_f1"], 6), val_loss=round(best["val_loss"], 6))
            except FloatingPointError as e:
                record.update(status="non_finite", error=str(e))
            except TrialTimeout as e:
                record.update(status="timeout", error=str(e))
            except torch.cuda.OutOfMemoryError as e:
                record.update(status="oom", error=str(e).splitlines()[0][:200])
            gc.collect()
            if args.device == "cuda":
                torch.cuda.empty_cache()
        record.update(epochs_run=len(record["epochs"]), duration_s=round(time.perf_counter() - t1, 1),
                      finished_at_utc=datetime.now(timezone.utc).isoformat(timespec="seconds"))
        runs.append(record)
        save_state(state, out("search_state.json"))
        export_tables(state, names, out)
        result = (f"Macro-F1 {record['val_macro_f1']:.4f}, en iyi epoch {record['best_epoch']}/{record['epochs_run']}"
                  if record["status"] == "ok" else f"{record['status']}: {record['error']}")
        n_ok = len(first_runs(name, runs, rs))
        n_rerun = sum(r["model"] == name and r["phase"] == "rerun" for r in runs)
        left = max(rs["valid_trials_per_model"] - n_ok, 0) + rs["rerun_top_k"] * len(rs["rerun_seeds"]) - n_rerun
        spent = [r["duration_s"] for r in runs if r["model"] == name and r["status"] != "invalid"]
        eta = f", {name} için kalan ~{np.mean(spent) * left / 3600:.1f} saat" if spent else ""
        print(f"\r{label}: {result}, {record['duration_s'] / 60:.1f} dk | "
              f"geçerli {n_ok}/{rs['valid_trials_per_model']}{eta}".ljust(110))

    def full_validation_task(run):
        nonlocal full_val
        if full_val is None:
            (X, y), _ = load_rows(pq, path["val"], features, np.arange(man["n_rows"]["val"]))
            full_val = torch.from_numpy(X), torch.from_numpy(y)
        name = run["model"]
        saved = torch.load(ckpt(name, run["trial_id"], run["seed"]), map_location=device, weights_only=True)
        if saved["config"] != run["hyperparameters"]["model"] or saved["best_epoch"] != run["best_epoch"]:
            sys.exit(f"[DUR] {name} deneme {run['trial_id']}: checkpoint kayıtla uyuşmuyor.")
        model = build_model(name, saved["config"], n_feat, k).to(device)
        model.load_state_dict(saved["state_dict"])
        score = evaluate(predict_logits(model, name, full_val[0], rs["eval_batch_size"], device), full_val[1], k)
        if not np.isfinite([score["loss"], score["macro_f1"]]).all():
            sys.exit(f"[DUR] {name} deneme {run['trial_id']}: bütün validation'da skor sonlu değil.")
        run.update(val_macro_f1_full=round(score["macro_f1"], 6), val_loss_full=round(score["loss"], 6))
        save_state(state, out("search_state.json"))
        print(f"      {name} deneme {run['trial_id']:>3} (seed {run['seed']}): "
              f"bütün validation Macro-F1 {score['macro_f1']:.4f} {lap()}")

    try:
        for name in chosen_models:
            while (task := next_task(name, candidates, runs, rs)) is not None:
                if args.hours is not None and time.time() - t0 > args.hours * 3600:
                    export_tables(state, names, out)
                    print(f"[ARA] {args.hours} saat doldu; {len(runs)} deneme kayıtlı. Aynı komutla devam eder.")
                    return
                kind, item, seed = task
                train_task(name, item, seed) if kind == "train" else full_validation_task(item)
            print(f"      {name}: tamamlandı {lap()}")
    except KeyboardInterrupt:
        print(f"\n[ARA] Durduruldu; {len(runs)} deneme kayıtlı. Aynı komutla devam eder "
              "(yarım kalan deneme baştan eğitilir).")
        return

    # ---------------- 4. Seçim ve rapor ----------------
    if not export_tables(state, names, out):
        sys.exit("[DUR] CSV güncellenemedi. Açık olduğu programı kapatıp aynı komutu yeniden çalıştır.")
    unfinished = [n for n in names if next_task(n, candidates, runs, rs) is not None]
    if unfinished:
        print(f"[ARA] Seçilen modeller bitti. Kalan modeller: {unfinished}. Seçim dördü bitince yapılır.")
        return
    print("[4/4] Seçim, figür ve rapor...")
    short = {n: len(first_runs(n, runs, rs)) for n in names
             if len(first_runs(n, runs, rs)) < rs["valid_trials_per_model"]}
    if short and not args.accept_shortfall:
        sys.exit(f"[DUR] {rs['max_draws_per_model']} çekimde {rs['valid_trials_per_model']} geçerli denemeye ulaşılamadı: "
                 f"{short}. Danışman kararı gerekir; seçim yapılmadı.")
    finalists = {n: rank_finalists(n, runs, rs) for n in names}
    without = [n for n in names if not finalists[n] or not finalists[n][0]["eligible"]]
    if without:
        sys.exit(f"[DUR] Üç eğitimi de geçerli aday yok: {without}. Seçim yapılmadı.")
    best = {n: finalists[n][0] for n in names}
    draw_figure(runs, names, best, rs, figure_stem)

    train_hours = sum(r["duration_s"] for r in runs) / 3600
    overview = pd.DataFrame([{
        "model": n, "drawn": sum(r["model"] == n and r["phase"] == "search" for r in runs),
        "valid": len(first_runs(n, runs, rs)), "invalid": len(first_runs(n, runs, rs, "invalid")),
        **{s: len(first_runs(n, runs, rs, s)) for s in FAILED},
        "rerun_failed": sum(r["model"] == n and r["phase"] == "rerun" and r["status"] != "ok" for r in runs),
        "hit_max_epochs": sum(r["model"] == n and r["stopped_by"] == "max_epochs" for r in runs),
        "hours": round(sum(r["duration_s"] for r in runs if r["model"] == n) / 3600, 2)} for n in names])
    tops = pd.DataFrame([row for n in names for row in finalists[n]]).round({"mean_val_macro_f1": 4, "sd_val_macro_f1": 4})
    hp_of = {n: next(c["hyperparameters"] for c in candidates[n] if c["trial_id"] == best[n]["trial_id"]) for n in names}
    chosen = pd.DataFrame([{"model": n, "trial_id": best[n]["trial_id"], "n_params": best[n]["n_params"],
                            "hyperparameters": json.dumps({**hp_of[n]["model"], **hp_of[n]["train"]})} for n in names])
    md = lambda d: d.to_markdown(index=False)
    commits = sorted({s["git_commit"] or "?" for s in state["sessions"]})
    dirty = any(s["git_dirty_tracked"] for s in state["sessions"])
    lines = [
        "# Random Search raporu (Aşama 07)" + (" — KESİT DENEMESİ" if man["partial"] else ""), "",
        f"- Run ID: `{state['run_id']}` | Git commit: {', '.join(f'`{c}`' for c in commits)} | "
        f"Commit edilmemiş değişiklik: {'VAR' if dirty else 'yok'}",
        f"- Ön işleme: `{man['run_id']}` | Split hash: `{man['split_hash']}` | Arama seed: {rs['seed']}, "
        f"ek seed'ler: {rs['rerun_seeds']}",
        f"- Cihaz: {gpu_name or 'CPU'} | PyTorch {torch.__version__} | Oturum sayısı: {len(state['sessions'])}",
        f"- Arama verisi: train {len(data['train'][1]):,}, validation {len(data['val'][1]):,} satır; test okunmadı",
        f"- Toplam deneme süresi: {train_hours:,.2f} saat", "",
        "## Bütçe ve başarısız denemeler", "", md(overview), "",
        "drawn: çekilen aday; valid: geçerli deneme; invalid: eğitilmeyen aday. non_finite, oom, timeout: başarısız "
        "ilk tarama denemeleri. hit_max_epochs: early stopping olmadan epoch sınırına ulaşan eğitimler.", "",
        "## En iyi adaylar (bütün validation, üç eğitim seed'i)", "", md(tops), "",
        "Seçim kuralı: üç eğitimin ortalama validation Macro-F1'i; eşitlikte az parametre, sonra küçük trial_id.", "",
        "## Seçilen ayarlar", "", md(chosen), "",
        "## Arama verisinin sınıf sayıları", "", md(pd.DataFrame(counts).rename_axis("class").reset_index()), "",
        "Bu skorlar seçim için kullanılan validation skorlarıdır; test başarımı değildir.",
    ]
    with open(out("search_report.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    # En son yazılır: varlığı aramanın bittiğini ve seçimin dondurulduğunu gösterir
    write_json({
        "search_run_id": state["run_id"], "frozen_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "git_commit": commit, "partial": man["partial"], "test_read": False, "preprocess_run_id": man["run_id"],
        "split_hash": man["split_hash"], "tuning_data_sha256": settings["tuning_data_sha256"],
        "search_trials_sha256": sha256_file(out("search_trials.csv")),
        "selection_rule": "mean val_macro_f1 of 3 tuning runs on full validation; ties: fewer params, then trial_id",
        "accepted_shortfall": short,
        "models": {n: {"trial_id": best[n]["trial_id"], "config": hp_of[n]["model"], "training": hp_of[n]["train"],
                       "n_params": best[n]["n_params"], "mean_val_macro_f1": round(best[n]["mean_val_macro_f1"], 6),
                       "sd_val_macro_f1": round(best[n]["sd_val_macro_f1"], 6), "best_epochs": best[n]["best_epochs"]}
                   for n in names}}, best_path)
    print(f"[OK] Rapor: {out('search_report.md')} | seçim: {best_path} {lap()}")


if __name__ == "__main__":
    main()
