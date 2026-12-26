"""
Aşama 09 - IDS metrikleri ve sonuç tabloları (protokol Bölüm 09)

Kilitli 20 checkpoint'i aynı yöntemle ölçer. Eğitim, seçim ya da ayar YAPMAZ.
Ayar: configs/protocol.yaml -> ids_evaluation, near_duplicate.primary_digits, test_access.

Kullanım:
    # 1) 100k kesit denemesi
    python src/evaluate_ids.py --allow-partial
    # 2) Train ve validation (test OKUNMAZ)
    python src/evaluate_ids.py
    # 3) Test: yalnız danışmanın yazılı G3 onayından sonra, BİR KEZ
    python src/evaluate_ids.py --open-test

Test koruması: --open-test verilmeden test satırları ve data/splits_v2/private/ okunmaz. Verildiğinde de betik şu koşulların
hepsi sağlanmadan DURUR (docs/test_access_policy.md Bölüm 4): test_access'te G3 onayı kayıtlı; commit edilmemiş değişiklik yok;
alert seçim kuralı commit edilmiş; sapma kaydında onaysız satır yok; 2. adım aynı kod, ayar ve checkpoint kilidiyle
tamamlanmış; test daha önce değerlendirilmemiş. Test okunmadan hemen önce açılma kaydı yazılır
(results/08_final/test_opening_record.md). Teknik hatayla yarım kalan koşu yalnız --technical-rerun "neden" ile yinelenir.

Yöntem:
  1. Validation ya da test feature'ları ham CSV'den okunur ve kilitli imputer + scaler ile dönüştürülür (yalnız transform).
     Validation'da sonuç Aşama 05 dosyasıyla birebir aynı olmalıdır; test aynı kodla hazırlanır.
  2. Her checkpoint için olasılıklar bir kez hesaplanır, bütün metrikler bunlardan çıkar. Macro-F1, Aşama 08'deki
     değerlerle aynı olmalıdır.
  3. Duyarlılık analizi (önceden yazılan kurallar, danışman onayı 2026-12-22):
       no_conflict        aynı feature vektörü başka ana sınıf da taşıyan satırlar çıkarılır
       no_near_duplicate  3 anlamlı basamağa yuvarlanınca train'de eşi olan satırlar çıkarılır

Tanımlar:
  - Bütün sınıflar sabit listeyle dahildir. Sıfıra bölünen precision/recall/F1 0 sayılır.
  - AP: sum((R_n - R_{n-1}) * P_n), basamaklı; trapez yöntemiyle hesaplanan PR alanı değildir. ROC-AUC trapezdir.
    Sınıf hiç yoksa ya da tek sınıf varsa AUC/AP boş kalır, nedeni auc_note sütununa yazılır; macro değer de boş kalır.
  - FAR = FP/(FP+TN), attack TPR/precision/F1: sekiz sınıflı tahminde bütün saldırılar "attack" olarak birleştirilir.
    Ayrı bir ikili model değildir.
  - Olasılık = ham softmax; kalibrasyon yapılmadı. ECE: en yüksek olasılık üzerinden 15 eşit genişlikte aralık.
    Brier: sınıflar üzerinden toplanan kare hata, satır ortalaması (0-2).
  - Süre: bellekteki (CPU) hazır girdiden sınıf olasılıklarının CPU'ya dönmesine kadar; veri aktarımı DAHİL, ön işleme HARİÇ.
  - Ortalama ve örnek standart sapma (ddof=1) seed'ler üzerindendir. Confusion matrix'ler seed başına yazılır; figürde satır
    bazında normalize edilmiş matrislerin ortalaması vardır, koşular toplanmaz.

Çıktılar (results/09_ids/):
  <split>/metrics.csv, metrics_summary.csv, per_class_metrics.csv, confusion_matrices.csv, reliability.csv
  val/ ve test/ ayrıca sensitivity.csv, curves.csv; latency.csv
  evaluation_report_<trainval|test>.md, evaluation_manifest_<trainval|test>.json
  figures/F5-F7 ve reliability_diagram yalnız test sonucudur; validation figürleri results/09_ids/val/ altındadır.
  data/predictions_v2/<split>/<model>_seed<NN>.parquet   satır bazında tahmin ve olasılıklar (Git dışında; val ve test)
"""
import argparse
import gc
import hashlib
import importlib.util
import os
import pickle
import platform
import sys
import time
from datetime import datetime, timezone

import numpy as np
import pandas as pd
import yaml

import preprocess
from near_duplicate import check_round_sig, hash_pair, round_sig
from preprocess import IAT, clean, load_split_codes, read_json, write_json
from random_search import keep_awake
from smoke_test import check_inputs, load_rows
from split_data import SPLITS, git, hardware, sha256_file
from train_final import json_hash

BENIGN = "Benign"
OVERALL = ["accuracy", "balanced_accuracy", "macro_precision", "macro_recall", "macro_f1", "weighted_precision",
           "weighted_recall", "weighted_f1", "mcc", "log_loss", "macro_roc_auc", "macro_ap", "far", "attack_tpr",
           "attack_precision", "attack_f1", "ece", "brier"]
CODE_FILES = ["src/evaluate_ids.py", "src/models.py", "src/training.py", "src/preprocess.py", "src/near_duplicate.py"]
SELECTION_RULE = "results/10_alerts/selection_rule.md"
OPENING_RECORD = "results/08_final/test_opening_record.md"
TEST_RUNS = "results/09_ids/test_runs.json"
F1_TOL = 1e-4                    # Aşama 08'de kaydedilen Macro-F1 ile izin verilen fark


def when_free(write, path):
    """Dosya Excel'de ya da bir görüntüleyicide açıksa kapanmasını bekler; uzun koşunun sonucu kaybolmaz."""
    warned = False
    while True:
        try:
            return write(path)
        except PermissionError:
            if not warned:
                print(f"\n[UYARI] {path} başka bir programda açık; kapatılması bekleniyor...")
                warned = True
            time.sleep(5)


# ----------------------------------------------------------------------------- metrikler
def class_curves(positive, score):
    """Tek sınıfın (one-vs-rest) ROC ve PR eğrisi, ROC-AUC ve AP. Tanımsızsa (None, neden)."""
    from sklearn.metrics import auc, precision_recall_curve, roc_curve
    n_pos = int(positive.sum())
    if n_pos == 0 or n_pos == len(positive):
        return None, "sınıf bu kümede yok" if n_pos == 0 else "kümede yalnız bu sınıf var"
    fpr, tpr, _ = roc_curve(positive, score, drop_intermediate=False)
    precision, recall, _ = precision_recall_curve(positive, score)
    ap = float(-np.sum(np.diff(recall) * precision[:-1]))        # sklearn average_precision_score ile aynı tanım
    return {"roc_auc": float(auc(fpr, tpr)), "ap": ap, "fpr": fpr, "tpr": tpr,
            "precision": precision[::-1], "recall": recall[::-1]}, ""


def curve_points(c, grid):
    """Eğrileri sabit noktalara indirger (figür için). ROC: FPR <= x iken en yüksek TPR; PR: recall >= x olan ilk precision."""
    roc = c["tpr"][np.searchsorted(c["fpr"], grid, side="right") - 1]
    pr = c["precision"][np.searchsorted(c["recall"], grid[1:], side="left")]   # recall = 0 noktası yapaydır, alınmaz
    return roc, pr


def score_predictions(y, prob, log_loss, classes, n_bins, grid=None):
    """Bir koşunun bir kümedeki bütün metrikleri. grid verilirse eğri noktalarını da döner."""
    from sklearn.metrics import confusion_matrix, matthews_corrcoef, precision_recall_fscore_support
    k, n, labels = len(classes), len(y), list(range(len(classes)))
    pred, conf = prob.argmax(1), prob.max(1)
    cm = confusion_matrix(y, pred, labels=labels)
    p, r, f, support = precision_recall_fscore_support(y, pred, labels=labels, zero_division=0)
    weight = support / n

    per_class, curves = [], []
    for i, name in enumerate(classes):
        c, note = class_curves(y == i, prob[:, i])
        per_class.append({"class": name, "precision": p[i], "recall": r[i], "f1": f[i], "support": int(support[i]),
                          "roc_auc": c["roc_auc"] if c else np.nan, "ap": c["ap"] if c else np.nan, "auc_note": note})
        if grid is not None:
            curves.append(curve_points(c, grid) if c else None)

    b = classes.index(BENIGN)                                     # negatif = Benign, pozitif = bütün saldırılar
    tn = int(cm[b, b])
    fp, fn = int(cm[b].sum()) - tn, int(cm[:, b].sum()) - tn
    tp = n - tn - fp - fn
    ratio = lambda a, total: a / total if total else np.nan

    bins = np.clip(np.ceil(conf * n_bins).astype(np.int64) - 1, 0, n_bins - 1)
    count = np.bincount(bins, minlength=n_bins)
    hits = np.bincount(bins, weights=(pred == y).astype(float), minlength=n_bins)
    total_conf = np.bincount(bins, weights=conf, minlength=n_bins)
    reliability = [{"bin": i + 1, "low": i / n_bins, "high": (i + 1) / n_bins, "n": int(count[i]),
                    "mean_confidence": ratio(total_conf[i], count[i]), "accuracy": ratio(hits[i], count[i])}
                   for i in range(n_bins)]

    column = lambda key: np.array([c[key] for c in per_class])    # np.mean: tek boş değer macro değeri de boş yapar
    overall = {
        "n_rows": n, "accuracy": float((pred == y).mean()), "balanced_accuracy": float(r[support > 0].mean()),
        "macro_precision": p.mean(), "macro_recall": r.mean(), "macro_f1": f.mean(),
        "weighted_precision": p @ weight, "weighted_recall": r @ weight, "weighted_f1": f @ weight,
        "mcc": float(matthews_corrcoef(y, pred)), "log_loss": log_loss,
        "macro_roc_auc": column("roc_auc").mean(), "macro_ap": column("ap").mean(),
        "far": ratio(fp, fp + tn), "attack_tpr": ratio(tp, tp + fn), "attack_precision": ratio(tp, tp + fp),
        "attack_f1": ratio(2 * tp, 2 * tp + fp + fn),
        "ece": float(np.abs(hits - total_conf).sum() / n),
        "brier": float(((prob ** 2).sum(1) - 2 * prob[np.arange(n), y] + 1).mean()),
        "n_classes_without_support": int((support == 0).sum()),
        "n_classes_never_predicted": int((cm.sum(0) == 0).sum())}
    return overall, per_class, cm, reliability, curves


def summarize(table, metrics):
    """Model x metrik: seed'ler üzerinden ortalama ve örnek standart sapma (ddof=1). Model sırası korunur."""
    return pd.DataFrame([{"model": m, "metric": c, "mean": g[c].mean(skipna=False), "sd": g[c].std(ddof=1, skipna=False),
                          "n_seeds": len(g)} for m, g in table.groupby("model", sort=False) for c in metrics])


def measure_latency(model, name, X, lat, device):
    """Isınma koşuları atılır. Süre: CPU'daki girdi -> cihaz -> softmax -> CPU."""
    import torch
    from models import to_input
    rows = []
    model.eval()
    for size in lat["batch_sizes"]:
        xb, ms = X[:size].cpu().clone(), []
        with torch.inference_mode():
            for _ in range(lat["warmup"] + lat["repeats"]):
                if device.type == "cuda":
                    torch.cuda.synchronize()
                t = time.perf_counter()
                torch.softmax(model(to_input(name, xb.to(device))), 1).cpu()      # .cpu() GPU'nun bitmesini bekler
                ms.append((time.perf_counter() - t) * 1000)
        ms = np.array(ms[lat["warmup"]:])
        rows.append({"batch_size": len(xb), "n_repeats": len(ms), "batch_ms_mean": ms.mean(),
                     "batch_ms_p50": np.percentile(ms, 50), "batch_ms_p95": np.percentile(ms, 95),
                     "ms_per_sample": ms.mean() / len(xb), "samples_per_s": len(xb) / ms.mean() * 1000})
    return rows


# ----------------------------------------------------------------------------- veri
def scan_csv(ds, audit, code, target, features, imputer, scaler, digits, chunksize):
    """CSV'nin yalnız feature sütunlarını okur; diğer setin satırları okunur okunmaz atılır.

    Döner: hedef setin satır numaraları, dönüştürülmüş float32 matrisi ve satır başına "train'de near-duplicate eşi var".
    """
    iat, start = features.index(IAT), 0
    ids, parts, query, train = [], [], [], []
    reader = pd.read_csv(ds["csv"], header=0, names=audit["columns"], usecols=features, chunksize=chunksize,
                         nrows=audit["nrows_limit"], low_memory=False)
    for ch in reader:
        end = start + len(ch)
        c = code[start:end]
        if len(c) != len(ch):
            sys.exit("[DUR] CSV'de audit'tekinden fazla satır var.")
        keep = (c == 0) | (c == target)
        X, is_target = ch.loc[keep, features].to_numpy(dtype="float64", na_value=np.nan), c[keep] == target
        del ch
        # near_duplicate.py ile aynı kural: ham değerler (negatif IAT dahil), Inf -> NaN, -0.0 -> 0.0
        raw = np.where(np.isfinite(X), X, np.nan) + 0.0
        h = np.column_stack(hash_pair(np.column_stack([round_sig(raw[:, j], digits) for j in range(raw.shape[1])])))
        train.append(h[~is_target])
        query.append(h[is_target])
        if is_target.any():
            ids.append(np.arange(start, end)[keep][is_target])
            parts.append(scaler.transform(imputer.transform(clean(X[is_target], iat)[0])).astype(np.float32))
        start = end
    if start != len(code):
        sys.exit(f"[DUR] CSV'den {start:,} satır okundu, audit'te {len(code):,}.")
    table = pd.DataFrame(np.concatenate(train), columns=["a", "b"]).drop_duplicates().assign(hit=True)
    query = pd.DataFrame(np.concatenate(query), columns=["a", "b"])
    matched = query.merge(table, how="left", on=["a", "b"])["hit"].notna().to_numpy()
    return np.concatenate(ids), np.concatenate(parts), matched


def load_locked_objects(man, artifacts):
    """Aşama 05'in imputer ve scaler'ı; manifestteki SHA-256 ile doğrulanır."""
    objects = []
    for name in ("imputer.pkl", "scaler.pkl"):
        path = os.path.join(artifacts, name)
        if not os.path.exists(path) or sha256_file(path) != man["files"][name]["sha256"]:
            sys.exit(f"[DUR] {path} yok ya da Aşama 05 manifestinden farklı.")
        with open(path, "rb") as f:
            objects.append(pickle.load(f))
    return objects


# ----------------------------------------------------------------------------- test erişimi
def code_hashes():
    """Satır sonu farkından etkilenmeyen kod özeti."""
    result = {}
    for path in CODE_FILES:
        with open(path, "rb") as f:
            result[path] = hashlib.sha256(f.read().replace(b"\r\n", b"\n")).hexdigest()
    return result


def check_test_access(access, settings, trainval_path, rerun_reason):
    """Test açılma koşulları. Eksik varsa hepsini yazar ve durur. Önceki test denemelerini döner."""
    problems = []
    if access["g3_approved"] is not True or not access["approval"] or not access["opened_by"]:
        problems.append("configs/protocol.yaml -> test_access: danışmanın yazılı G3 onayı kayıtlı değil")
    if git("status", "--porcelain", "--untracked-files=no") != "":
        problems.append("commit edilmemiş değişiklik var ya da Git çalışmıyor")
    problems += [f"commit edilmemiş dosya: {p}" for p in (SELECTION_RULE, *CODE_FILES) if not git("ls-files", p)]
    log = pd.read_csv("docs/deviation_log.csv", dtype=str).fillna("")
    if (log["approved_by"].str.strip() == "").any():
        problems.append("docs/deviation_log.csv içinde onaysız kayıt var")
    if not os.path.exists(trainval_path):
        problems.append("train/validation değerlendirmesi yapılmamış (önce komutu --open-test olmadan çalıştır)")
    else:
        done = read_json(trainval_path)
        if done["settings"] != settings or done["code_sha256"] != code_hashes():
            problems.append("kod, ayar ya da checkpoint kilidi train/validation değerlendirmesinden sonra değişmiş; onu yinele")
    previous = read_json(TEST_RUNS) if os.path.exists(TEST_RUNS) else []
    if any(r["finished"] for r in previous):
        problems.append("test zaten değerlendirilmiş; ikinci değerlendirme yapılmaz")
    elif previous and not rerun_reason:
        problems.append('önceki test koşusu yarım kalmış; teknik nedeni --technical-rerun "neden" ile yaz')
    elif rerun_reason and not previous:
        problems.append("--technical-rerun yalnız yarım kalmış bir test koşusundan sonra kullanılır")
    if problems:
        sys.exit("[DUR] Test açılmadı. Eksik koşullar:\n  - " + "\n  - ".join(problems))
    return previous


def write_opening_record(attempts, access, split_hash, manifest_sha):
    """Test okunmadan önce yazılır; her deneme kayıtta kalır."""
    write_json(attempts, TEST_RUNS)
    lines = ["# Test açılma kaydı", "", "> `src/evaluate_ids.py --open-test` tarafından, test okunmadan hemen önce yazıldı.",
             "> Koşullar: `docs/test_access_policy.md` Bölüm 4.", ""]
    for a in attempts:
        lines += ["| Alan | Değer |", "|---|---|", f"| Tarih ve saat (UTC) | {a['started_at_utc']} |",
                  f"| Açan | {access['opened_by']} |", f"| G3 onayı (tarih, belge) | {access['approval']} |",
                  f"| Git commit | `{a['git_commit']}` |", f"| Split hash | `{split_hash}` |",
                  f"| Checkpoint manifesti SHA-256 | `{manifest_sha}` |", f"| Değerlendirme komutu | `{a['command']}` |",
                  f"| run_id | `{a['run_id']}` |"]
        lines += [f"| Teknik tekrar nedeni | {a['rerun_reason']} |"] if a["rerun_reason"] else []
        lines += [""]
    with open(OPENING_RECORD, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))


# ----------------------------------------------------------------------------- figürler
COLORS = ["#257de0", "#f47230", "#00b894", "#f2a600"]            # renk modele bağlıdır (config sırası)
DASHES = ["-", (0, (5, 1.5)), (0, (5, 1.5, 1, 1.5)), (0, (1, 1.2))]
INK, MUTED, GRID = "#191919", "#666666", "#e7e7e7"


def setup_plot():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({"font.size": 8, "text.color": INK, "axes.labelcolor": MUTED, "xtick.color": MUTED,
                         "ytick.color": MUTED, "axes.edgecolor": GRID, "pdf.fonttype": 42})
    return plt


def save_figure(plt, fig, stem):
    os.makedirs(os.path.dirname(stem), exist_ok=True)
    for suffix in (".png", ".pdf"):
        when_free(lambda path: fig.savefig(path, dpi=400, bbox_inches="tight"), stem + suffix)
    plt.close(fig)


def clean_axes(ax):
    ax.set_axisbelow(True)
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.tick_params(length=0)


def draw_scores(metrics, names, split_label, stem):
    """F5: her model için seed değerleri (küçük noktalar) ve ortalama ± SS."""
    plt = setup_plot()
    fig, axes = plt.subplots(1, 3, figsize=(7.2, 2.3), sharey=True)
    for ax, (col, title) in zip(axes, (("macro_f1", "Macro-F1"), ("macro_ap", "Macro AP"),
                                       ("far", "False alarm rate (lower is better)"))):
        for i, name in enumerate(names):
            v = metrics.loc[metrics["model"] == name, col].to_numpy()
            ax.plot(v, np.full(len(v), i + 0.2), "o", color=COLORS[0], alpha=0.35, markersize=3, markeredgewidth=0)
            ax.errorbar(v.mean(), i, xerr=v.std(ddof=1), fmt="o", color=COLORS[0], markersize=5, capsize=2.5, linewidth=1.2)
            ax.annotate(f"{v.mean():.3f} ± {v.std(ddof=1):.3f}", (v.mean(), i), xytext=(0, 6), textcoords="offset points",
                        ha="center", fontsize=7)
        ax.set_title(title, loc="left", fontsize=8.5, color=INK)
        ax.set_yticks(range(len(names)), names)
        ax.set_ylim(len(names) - 0.5, -0.7)
        ax.margins(x=0.25)
        ax.locator_params(axis="x", nbins=4)
        ax.grid(axis="x", color=GRID, linewidth=0.6)
        clean_axes(ax)
    fig.supxlabel(f"{split_label} score, mean ± SD over seeds", fontsize=8, color=MUTED)
    fig.tight_layout()
    save_figure(plt, fig, stem)


def draw_confusion(matrices, names, classes, stem):
    """F6: satır bazında normalize edilmiş confusion matrix'lerin seed ortalaması (%)."""
    from matplotlib.colors import LinearSegmentedColormap
    plt = setup_plot()
    cmap = LinearSegmentedColormap.from_list("blue", ["#ffffff", COLORS[0], "#0b3a73"])
    fig, axes = plt.subplots(2, 2, figsize=(7.2, 7.4), sharex=True, sharey=True)
    for ax, name in zip(axes.flat, names):
        share = np.mean([m / m.sum(1, keepdims=True) for m in matrices[name]], axis=0) * 100
        ax.imshow(share, cmap=cmap, vmin=0, vmax=100)
        for i in range(len(classes)):
            for j in range(len(classes)):
                ax.text(j, i, f"{share[i, j]:.1f}", ha="center", va="center", fontsize=5.5,
                        color="white" if share[i, j] > 45 else INK)
        ax.set_title(name, loc="left", fontsize=9, color=INK)
        ax.set_xticks(range(len(classes)), classes, rotation=45, ha="right")
        ax.set_yticks(range(len(classes)), classes)
        ax.spines[:].set_visible(False)
        ax.tick_params(length=0)
    fig.supxlabel("Predicted class", fontsize=8, color=MUTED)
    fig.supylabel("True class (rows sum to 100%)", fontsize=8, color=MUTED)
    fig.tight_layout()
    save_figure(plt, fig, stem)


def draw_curves(curves, kind, names, classes, stem):
    """F7: sınıf başına ve macro ortalama one-vs-rest eğrisi; çizgi, seed eğrilerinin ortalamasıdır."""
    from matplotlib.lines import Line2D
    plt = setup_plot()
    fig, axes = plt.subplots(3, 3, figsize=(7.2, 7), sharex=True, sharey=True)
    data = curves[curves["curve"] == kind]
    for ax, cls in zip(axes.flat, [*classes, "Macro average"]):
        for i, name in enumerate(names):
            d = data[(data["model"] == name) & (data["class"] == cls)]
            ax.plot(d["x"], d["y"], color=COLORS[i], linestyle=DASHES[i], linewidth=1.2)
        ax.set_title(cls, loc="left", fontsize=8.5, color=INK, fontweight="bold" if cls == "Macro average" else "normal")
        ax.set_xlim(0, 1)
        ax.set_ylim(0, 1.02)
        ax.grid(color=GRID, linewidth=0.6)
        clean_axes(ax)
    fig.legend(handles=[Line2D([], [], color=COLORS[i], linestyle=DASHES[i], linewidth=1.5, label=n)
                        for i, n in enumerate(names)], loc="upper center", ncol=4, frameon=False, bbox_to_anchor=(0.5, 1.0))
    fig.supxlabel("False positive rate" if kind == "roc" else "Recall", fontsize=8, color=MUTED)
    fig.supylabel("True positive rate" if kind == "roc" else "Precision", fontsize=8, color=MUTED)
    fig.tight_layout(rect=(0, 0, 1, 0.97))
    save_figure(plt, fig, stem)


def draw_reliability(reliability, names, stem):
    """Güvenilirlik diyagramı: her çizgi bir seed; köşegen kusursuz kalibrasyondur."""
    plt = setup_plot()
    fig, axes = plt.subplots(1, len(names), figsize=(7.2, 2.3), sharex=True, sharey=True)
    for ax, name in zip(axes, names):
        ax.plot([0, 1], [0, 1], color=MUTED, linewidth=0.8, linestyle=(0, (4, 3)))
        for _, d in reliability[(reliability["model"] == name) & (reliability["n"] > 0)].groupby("seed"):
            ax.plot(d["mean_confidence"], d["accuracy"], "-o", color=COLORS[0], alpha=0.6, linewidth=1, markersize=2.5,
                    clip_on=False)
        ax.set_title(name, loc="left", fontsize=9, color=INK)
        ax.set_xlim(0, 1)
        ax.set_ylim(0, 1)
        ax.set_xticks([0, 0.5, 1], ["0", "0.5", "1"])
        ax.grid(color=GRID, linewidth=0.6)
        clean_axes(ax)
    axes[0].set_ylabel("Accuracy")
    fig.supxlabel("Max softmax score (uncalibrated)", fontsize=8, color=MUTED)
    fig.tight_layout()
    save_figure(plt, fig, stem)


# ----------------------------------------------------------------------------- rapor
def pm(table, metrics, names):
    """Model x metrik tablosu: ortalama ± SS."""
    cell = lambda v: "N/A" if v.isna().any() else f"{v.mean():.4f} ± {v.std(ddof=1):.4f}"
    return pd.DataFrame([{"model": m, **{label: cell(table.loc[table["model"] == m, col])
                                         for col, label in metrics.items()}} for m in names])


def split_sections(split, t, names, classes, train_s):
    """Raporun bir sete ait tabloları."""
    md = lambda d: d.to_markdown(index=False)
    m = t["metrics"]
    main_table = pm(m, {"accuracy": "Accuracy", "macro_f1": "Macro-F1", "macro_ap": "Macro AP", "far": "FAR", "mcc": "MCC"}, names)
    main_table["Train s"] = [f"{train_s[n].mean():,.0f} ± {train_s[n].std(ddof=1):,.0f}" for n in names]
    f1 = pd.DataFrame([{"class": c, "support": int(g["support"].iloc[0]),
                        **{n: pm(g, {"f1": "f1"}, [n])["f1"].iloc[0] for n in names}}
                       for c, g in t["per_class"].groupby("class", sort=False)])
    ap = pd.DataFrame([{"class": c, **{n: pm(g, {"ap": "ap"}, [n])["ap"].iloc[0] for n in names}}
                       for c, g in t["per_class"].groupby("class", sort=False)])
    lines = [f"## {split}", "", f"Satır: {int(m['n_rows'].iloc[0]):,}", "",
             f"### T1. IDS performansı ({split})", "", md(main_table), "",
             "### Diğer genel metrikler", "",
             md(pm(m, {"balanced_accuracy": "Balanced acc.", "macro_precision": "Macro P", "weighted_precision": "Weighted P",
                       "weighted_recall": "Weighted R", "weighted_f1": "Weighted F1", "log_loss": "Log loss",
                       "macro_roc_auc": "Macro ROC-AUC"}, names)), "",
             md(pm(m, {"attack_tpr": "Attack TPR", "attack_precision": "Attack P", "attack_f1": "Attack F1", "ece": "ECE",
                       "brier": "Brier"}, names)), "",
             "### Sınıf bazında F1", "", md(f1), "", "### Sınıf bazında AP", "", md(ap), ""]
    notes = t["per_class"].loc[t["per_class"]["auc_note"] != "", ["class", "auc_note"]].drop_duplicates()
    if len(notes):
        lines += ["AUC/AP tanımsız: " + "; ".join(f"{r['class']} ({r['auc_note']})" for _, r in notes.iterrows()), ""]
    never = m[m["n_classes_never_predicted"] > 0]
    if len(never):
        lines += ["Hiç tahmin edilmeyen sınıfı olan koşular: "
                  + ", ".join(f"{r['model']} seed {r['seed']}" for _, r in never.iterrows()), ""]
    if "sensitivity" in t:
        rows = []
        for subset, g in (("all", m), *t["sensitivity"].groupby("subset", sort=False)):
            rows.append(pm(g, {"macro_f1": "Macro-F1", "accuracy": "Accuracy", "macro_ap": "Macro AP", "far": "FAR"}, names)
                        .assign(subset=subset, n_rows=int(g["n_rows"].iloc[0])))
        cols = ["subset", "n_rows", "model", "Macro-F1", "Accuracy", "Macro AP", "FAR"]
        lines += [f"### Duyarlılık analizi ({split})", "", md(pd.concat(rows)[cols]), "",
                  "all: ana sonuç. no_conflict: aynı feature vektörü başka ana sınıf da taşıyan satırlar çıkarıldı. "
                  "no_near_duplicate: train'de yuvarlanmış eşi olan satırlar çıkarıldı. Alt kümelerin sınıf dağılımı farklıdır; "
                  "farkın bir bölümü bundan gelir.", ""]
    return lines


# ----------------------------------------------------------------------------- ana akış
def main():
    ap = argparse.ArgumentParser(description="Aşama 09: kilitli 20 checkpoint'in ölçümü. Varsayılan: train ve validation; test okunmaz.")
    ap.add_argument("--config", default="configs/protocol.yaml")
    ap.add_argument("--device", default="cuda", choices=["cuda", "cpu"])
    ap.add_argument("--chunksize", type=int, default=1_000_000)
    ap.add_argument("--allow-partial", action="store_true", help="100k kesit denemesi (kesit checkpoint'leriyle).")
    ap.add_argument("--open-test", action="store_true", help="TEST SETİNİ AÇAR. Yalnız yazılı G3 onayından sonra, bir kez.")
    ap.add_argument("--technical-rerun", default=None, metavar="NEDEN", help="Teknik hatayla yarım kalan test koşusunu yinele.")
    args = ap.parse_args()
    t0 = time.time()
    lap = lambda: f"({(time.time() - t0) / 60:,.1f} dk)"
    if args.open_test and args.allow_partial:
        sys.exit("[DUR] Kesit denemesinde test açılmaz.")
    if args.technical_rerun and not args.open_test:
        sys.exit("[DUR] --technical-rerun yalnız --open-test ile kullanılır.")

    # ---------------- 1. Kontroller ----------------
    print("[1/4] Paket, ayar ve girdi kontrolleri...")
    missing = [p for p in ("pyarrow", "tabulate", "sklearn", "torch", "matplotlib") if importlib.util.find_spec(p) is None]
    if missing:
        sys.exit(f"[HATA] Eksik paket: {missing}. Komutu .venv\\Scripts\\python ile çalıştır.")
    import pyarrow.parquet as pq
    import training                                # torch'tan önce: deterministik CUDA ayarını yapar
    import torch
    from models import build_model, count_parameters
    if args.device == "cuda" and not torch.cuda.is_available():
        sys.exit("[HATA] GPU görünmüyor. Sürücüyü kontrol et.")
    device = torch.device(args.device)
    check_round_sig()

    with open(args.config, "rb") as f:
        cfg_bytes = f.read()
    cfg = yaml.safe_load(cfg_bytes.decode("utf-8"))
    ds, ev, names, classes = cfg["dataset"], cfg["ids_evaluation"], cfg["models"], list(cfg["dataset"]["classes"])
    k, digits = len(classes), cfg["near_duplicate"]["primary_digits"]
    grid = np.linspace(0, 1, ev["curve_points"])
    tail = "_sample" if args.allow_partial else ""
    split_dir, artifacts, out_dir = f"results/04_split_v2{tail}", f"artifacts/preprocess_v2{tail}", f"results/09_ids{tail}"
    lock_path = f"results/08_final{tail}/checkpoint_manifest.json" if tail else "artifacts/checkpoint_manifest.json"

    audit = read_json(f"results/audit_v2{tail}/dataset_manifest.json")
    split_man = read_json(f"{split_dir}/split_manifest.json")
    near_man = read_json(f"{split_dir}/near_duplicate/near_duplicate_manifest.json")
    man = read_json(f"results/05_preprocess_v2{tail}/preprocess_manifest.json")
    lock = read_json(lock_path)
    features = read_json(f"{artifacts}/feature_order.json")
    check_inputs(man, features, read_json(f"{artifacts}/label_encoder.json"), classes, args.allow_partial)
    csv_features, assign_path = preprocess.check_inputs(audit, split_man, ds)
    if csv_features != features:
        sys.exit("[DUR] Feature sırası audit ile ön işleme arasında farklı.")
    if len({man["split_hash"], split_man["split_hash"], near_man["split_hash"], lock["split_hash"]}) != 1:
        sys.exit("[DUR] Split, near-duplicate, ön işleme ve checkpoint kilidi aynı split'e ait değil.")
    if lock["preprocess_params_sha256"] != man["params_sha256"] or lock["partial"] != args.allow_partial:
        sys.exit("[DUR] Checkpoint kilidi bu ön işlemeye ait değil.")
    ckpts = lock["checkpoints"]
    if sorted((c["model"], c["seed"]) for c in ckpts) != sorted((m, s) for m in names for s in lock["seeds"]):
        sys.exit("[DUR] Checkpoint kilidinde eksik ya da fazla koşu var.")
    if not args.allow_partial and lock["seeds"] != cfg["final_seeds"]:
        sys.exit("[DUR] Checkpoint kilidindeki seed'ler protocol.yaml'dan farklı.")
    changed = [c["checkpoint"] for c in ckpts if not os.path.exists(c["checkpoint"]) or sha256_file(c["checkpoint"]) != c["sha256"]]
    if changed:
        sys.exit(f"[DUR] Kayıp ya da değişmiş checkpoint: {changed}")
    runs = pd.read_csv(f"results/08_final{tail}/final_runs.csv").set_index(["model", "seed"]).sort_index()
    imputer, scaler = load_locked_objects(man, artifacts)

    settings = {"ids_evaluation": ev, "near_duplicate_digits": digits, "classes": classes, "features": features,
                "models": names, "seeds": lock["seeds"], "split_hash": man["split_hash"],
                "preprocess_params_sha256": man["params_sha256"], "checkpoint_lock": json_hash(lock), "device": args.device}
    trainval_path = f"{out_dir}/evaluation_manifest_trainval.json"
    now, commit = datetime.now(timezone.utc), git("rev-parse", "HEAD")
    run_id = now.strftime(f"ids_{'test' if args.open_test else 'trainval'}_%Y%m%dT%H%M%SZ")
    previous = check_test_access(cfg["test_access"], settings, trainval_path, args.technical_rerun) if args.open_test else []
    target = "test" if args.open_test else "val"
    splits = ["test"] if args.open_test else ["train", "val"]
    gpu_name = torch.cuda.get_device_name(0) if args.device == "cuda" else None
    print(f"      tamam; {len(ckpts)} checkpoint kilitle aynı; cihaz: {gpu_name or 'CPU'} {lap()}")

    # ---------------- 2. Veri ----------------
    attempts = []
    if args.open_test:
        command = "python src/evaluate_ids.py --open-test" + (f' --technical-rerun "{args.technical_rerun}"' if args.technical_rerun else "")
        attempts = [*previous, {"run_id": run_id, "started_at_utc": now.isoformat(timespec="seconds"), "git_commit": commit,
                                "command": command, "rerun_reason": args.technical_rerun, "finished": False}]
        write_opening_record(attempts, cfg["test_access"], man["split_hash"], sha256_file(lock_path))
        print(f"      TEST AÇILIYOR; kayıt: {OPENING_RECORD}")
    print(f"[2/4] {', '.join(splits)} hazırlanıyor...")
    code = load_split_codes(assign_path, split_man, audit["n_rows"])
    row_id, X, has_near = scan_csv(ds, audit, code, SPLITS.index(target), features, imputer, scaler, digits, args.chunksize)
    del code
    data = {}
    if args.open_test:
        label_file = split_man["files"]["test_labels_private"]
        if sha256_file(label_file["path"]) != label_file["sha256"]:
            sys.exit("[DUR] Test etiket dosyası split manifestinden farklı.")
        labels = pd.read_parquet(label_file["path"])
        if not np.array_equal(labels["row_id"].to_numpy(), row_id):
            sys.exit("[DUR] Test etiketlerinin satır numaraları CSV'den okunanlarla aynı değil.")
        y = labels["main_class"].astype(pd.CategoricalDtype(classes)).cat.codes.to_numpy().astype(np.int64)
        data["test"] = X, y
    else:
        for s in splits:
            data[s], _ = load_rows(pq, man["files"][f"{s}.parquet"]["path"], features, np.arange(man["n_rows"][s]))
        # Test aynı kodla hazırlanacağı için validation burada CSV'den de üretilir ve dosyayla karşılaştırılır
        saved_id = pq.read_table(man["files"]["val.parquet"]["path"], columns=["row_id"]).column(0).to_numpy()
        if not np.array_equal(saved_id, row_id) or not np.array_equal(data["val"][0], X):
            sys.exit("[DUR] CSV'den hazırlanan validation, Aşama 05 dosyasıyla birebir aynı değil.")
        print(f"      validation CSV'den yeniden üretildi; Aşama 05 dosyasıyla birebir aynı {lap()}")
    del X
    dist = pd.read_csv(f"{split_dir}/split_class_distribution.csv").set_index(["split", "class"])["n_rows"]
    for s in splits:
        X_s, y_s = data[s]
        if np.bincount(y_s, minlength=k).tolist() != [int(dist[(s, c)]) for c in classes] or not np.isfinite(X_s).all():
            sys.exit(f"[DUR] {s}: sınıf sayıları Aşama 04'ten farklı ya da NaN/Inf var.")
        data[s] = torch.from_numpy(X_s).to(device), y_s
    near = next(r for r in near_man["overlap"] if r["primary"] and (r["query"], r["reference"]) == (target, "train"))
    if near_man["primary_digits"] != digits or (len(has_near), int(has_near.sum())) != (near["n_rows"], near["n_rows_matched"]):
        sys.exit(f"[DUR] Near-duplicate sayısı Aşama 04'ten farklı: {int(has_near.sum()):,} / {near['n_rows_matched']:,}")
    assign = pd.read_parquet(assign_path, columns=["row_id", "split", "in_conflict_group"])
    assign = assign[assign["split"] == target]
    if not np.array_equal(assign["row_id"].to_numpy(), row_id):
        sys.exit("[DUR] split_assignment satır sırası CSV ile aynı değil.")
    subsets = {"no_conflict": ~assign["in_conflict_group"].to_numpy(), "no_near_duplicate": ~has_near}
    if list(subsets) != ev["sensitivity"]:
        sys.exit(f"[HATA] ids_evaluation.sensitivity bu betiğin kurallarıyla aynı değil: {ev['sensitivity']}")
    del assign
    print("      " + ", ".join(f"{s} {len(data[s][1]):,}" for s in splits) + " satır; alt kümeler: "
          + ", ".join(f"{n} {int(v.sum()):,}" for n, v in subsets.items()) + f" {lap()}")

    # ---------------- 3. Ölçüm ----------------
    print("[3/4] Checkpoint'ler ölçülüyor...")
    keep_awake()
    rows = {s: {key: [] for key in ("metrics", "per_class", "confusion", "reliability", "sensitivity")} for s in splits}
    matrices, points, latency, prediction_files = {n: [] for n in names}, {n: [] for n in names}, [], {}
    for i, c in enumerate(ckpts):
        name, seed = c["model"], c["seed"]
        key = {"model": name, "seed": seed}
        saved = torch.load(c["checkpoint"], map_location="cpu", weights_only=True)
        if saved["features"] != features or saved["classes"] != classes or saved["split_hash"] != man["split_hash"]:
            sys.exit(f"[DUR] {c['checkpoint']}: feature, sınıf sırası ya da split bu veriyle aynı değil.")
        model = build_model(name, saved["config"], len(features), k).to(device)
        model.load_state_dict(saved["state_dict"])
        if not args.open_test:
            latency += [{**key, "n_params": count_parameters(model), "file_bytes": os.path.getsize(c["checkpoint"]), **r}
                        for r in measure_latency(model, name, data["val"][0], ev["latency"], device)]
        for s in splits:
            X_s, y_s = data[s]
            logits = training.predict_logits(model, name, X_s, ev["eval_batch_size"], device).double()
            if not torch.isfinite(logits).all():
                sys.exit(f"[DUR] {name} seed {seed} {s}: sonlu olmayan çıktı.")
            loss = torch.nn.functional.cross_entropy(logits, torch.from_numpy(y_s), reduction="none").numpy()
            prob = torch.softmax(logits, 1).numpy()
            del logits
            overall, per_class, cm, reliability, curves = score_predictions(
                y_s, prob, float(loss.mean()), classes, ev["ece_bins"], grid if s == target else None)
            expected = {"train": runs.loc[(name, seed), "train_macro_f1"], "val": c["val_macro_f1"]}.get(s)
            if expected is not None and abs(overall["macro_f1"] - expected) > F1_TOL:
                sys.exit(f"[DUR] {name} seed {seed} {s}: Macro-F1 {overall['macro_f1']:.6f}, Aşama 08'de {expected:.6f}.")
            rows[s]["metrics"].append({**key, "split": s, **overall})
            rows[s]["per_class"] += [{**key, "split": s, **r} for r in per_class]
            rows[s]["confusion"] += [{**key, "split": s, "true": classes[a], "predicted": classes[b], "n": int(cm[a, b])}
                                     for a in range(k) for b in range(k)]
            rows[s]["reliability"] += [{**key, "split": s, **r} for r in reliability]
            if s != target:
                continue
            matrices[name].append(cm)
            points[name].append(curves)
            for subset, mask in subsets.items():
                score = score_predictions(y_s[mask], prob[mask], float(loss[mask].mean()), classes, ev["ece_bins"])[0]
                rows[s]["sensitivity"].append({**key, "split": s, "subset": subset, **score})
            path = f"data/predictions_v2{tail}/{s}/{name}_seed{seed}.parquet"
            os.makedirs(os.path.dirname(path), exist_ok=True)
            table = pd.DataFrame({"row_id": row_id, "y_true": y_s.astype(np.int8), "y_pred": prob.argmax(1).astype(np.int8)})
            table[[f"p_{x}" for x in classes]] = prob.astype(np.float32)
            table.to_parquet(path, index=False)
            prediction_files[path] = sha256_file(path)
        print(f"      {i + 1}/{len(ckpts)} {name} seed {seed}: {target} Macro-F1 {overall['macro_f1']:.4f}, "
              f"Macro AP {overall['macro_ap']:.4f}, FAR {overall['far']:.4f} {lap()}")
        del model, saved, prob, loss
        gc.collect()

    # ---------------- 4. Tablo, figür, rapor ----------------
    print("[4/4] Tablolar, figürler ve rapor...")
    tables, sections, output_files = {}, [], []

    def save_table(table, path):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        when_free(lambda target_path: table.to_csv(target_path, index=False, float_format="%.6f"), path)
        output_files.append(path)

    for s in splits:
        tables[s] = {key: pd.DataFrame(v) for key, v in rows[s].items() if v}
        for key, filename in (("metrics", "metrics"), ("per_class", "per_class_metrics"), ("confusion", "confusion_matrices"),
                              ("reliability", "reliability"), ("sensitivity", "sensitivity")):
            if key in tables[s]:
                save_table(tables[s][key], f"{out_dir}/{s}/{filename}.csv")
        save_table(summarize(tables[s]["metrics"], OVERALL), f"{out_dir}/{s}/metrics_summary.csv")
        sections += split_sections(s, tables[s], names, classes, {n: runs.loc[n, "duration_s"] for n in names})

    curve_rows = []
    for name in names:
        for kind, x in ((0, grid), (1, grid[1:])):
            per_class = [np.mean([seed_curves[c][kind] for seed_curves in points[name]], axis=0)
                         if all(seed_curves[c] is not None for seed_curves in points[name]) else np.full(len(x), np.nan)
                         for c in range(k)]
            for cls, line in zip([*classes, "Macro average"], [*per_class, np.mean(per_class, axis=0)]):
                curve_rows.append(pd.DataFrame({"model": name, "curve": ("roc", "pr")[kind], "class": cls, "x": x, "y": line}))
    curves = pd.concat(curve_rows)
    save_table(curves, f"{out_dir}/{target}/curves.csv")
    figure_dir = "figures" if args.open_test else f"{out_dir}/{target}"
    label = {"test": "Test", "val": "Validation"}[target]
    draw_scores(tables[target]["metrics"], names, label, f"{figure_dir}/F5_model_scores")
    draw_confusion(matrices, names, classes, f"{figure_dir}/F6_confusion_matrices")
    draw_curves(curves, "roc", names, classes, f"{figure_dir}/F7_roc_curves")
    draw_curves(curves, "pr", names, classes, f"{figure_dir}/F7_pr_curves")
    draw_reliability(tables[target]["reliability"], names, f"{figure_dir}/reliability_diagram")

    dirty = bool(git("status", "--porcelain", "--untracked-files=no")) if not args.open_test else False
    lines = [
        f"# IDS değerlendirme raporu (Aşama 09): {', '.join(splits)}" + (" — KESİT DENEMESİ" if args.allow_partial else ""), "",
        f"- Run ID: `{run_id}` | Git commit: `{commit}` | Commit edilmemiş değişiklik: {'VAR' if dirty else 'yok'}",
        f"- Checkpoint kilidi: `{lock['run_id']}` | Ön işleme: `{man['run_id']}` | Split hash: `{man['split_hash']}`",
        f"- Seed'ler: {lock['seeds']} | Cihaz: {gpu_name or 'CPU'} | PyTorch {torch.__version__}",
        "- Test seti: " + (f"açıldı; kayıt `{OPENING_RECORD}`" if args.open_test else "okunmadı"),
        f"- Süre: {(time.time() - t0) / 60:.1f} dk", "",
        "Değerler seed'ler üzerinden ortalama ± örnek standart sapmadır (ddof=1). Sapma yalnız aynı split'teki seed farkını "
        "gösterir. Balanced accuracy, bütün sınıflar bulunduğunda macro recall ile aynıdır.", "", *sections]
    if latency:
        lat = pd.DataFrame(latency)
        save_table(lat, f"{out_dir}/latency.csv")
        cost = []
        for (n, size), g in lat.groupby(["model", "batch_size"], sort=False):
            cost.append({"model": n, "batch": size, "parametre": int(g["n_params"].iloc[0]),
                         "dosya KB": round(g["file_bytes"].mean() / 1024, 1),
                         "p50 ms/batch": round(g["batch_ms_p50"].mean(), 3), "p95 ms/batch": round(g["batch_ms_p95"].mean(), 3),
                         "ms/örnek": round(g["ms_per_sample"].mean(), 4), "örnek/s": f"{g['samples_per_s'].mean():,.0f}"})
        lines += ["## Maliyet", "", pd.DataFrame(cost).to_markdown(index=False), "",
                  f"{ev['latency']['warmup']} ısınma + {ev['latency']['repeats']} ölçüm; seed ortalaması. CPU-GPU veri aktarımı "
                  "dahil, ön işleme hariç. p95 on ölçümden hesaplandığı için kabadır.", ""]
    if not args.open_test:
        lines += ["Early stopping ve model seçimi validation ile yapıldığı için validation skorları iyimserdir; "
                  "train skorları görülmüş veriye aittir. İkisi de test başarımı değildir.", ""]
    suffix = "test" if args.open_test else "trainval"
    report_path = f"{out_dir}/evaluation_report_{suffix}.md"
    with open(report_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    output_files.append(report_path)
    # En son yazılır: varlığı değerlendirmenin eksiksiz bittiğini gösterir
    write_json({
        "run_id": run_id, "created_at_utc": now.isoformat(timespec="seconds"), "git_commit": commit, "git_dirty_tracked": dirty,
        "config_sha256": hashlib.sha256(cfg_bytes).hexdigest(), "partial": args.allow_partial, "test_read": args.open_test,
        "splits": splits, "settings": settings, "code_sha256": code_hashes(), "checkpoint_lock_run_id": lock["run_id"],
        "subset_rows": {n: int(v.sum()) for n, v in subsets.items()}, "gpu": gpu_name, "hardware": hardware(),
        "versions": {"python": platform.python_version(), "numpy": np.__version__, "pandas": pd.__version__,
                     "torch": torch.__version__, "cuda": torch.version.cuda},
        "files": {p: sha256_file(p) for p in output_files}, "prediction_files": prediction_files,
        "elapsed_s": round(time.time() - t0, 1)}, f"{out_dir}/evaluation_manifest_{suffix}.json")
    if args.open_test:
        attempts[-1]["finished"] = True
        write_json(attempts, TEST_RUNS)
    print(f"[OK] Rapor: {report_path} {lap()}")


if __name__ == "__main__":
    main()
