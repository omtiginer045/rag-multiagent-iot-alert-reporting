"""
Aşama 15 - F1 (deney akışı), F2 (sınıf dağılımı) ve F8 (ajan mimarileri) figürleri (protokol Ek D)

Kullanım:
    python src/make_diagrams.py

Veri satırı okumaz: sayılar configs/protocol.yaml, configs/agents.yaml ve split özet dosyalarından alınır.
Çıktılar: figures/F1_pipeline, F2_class_distribution, F8_architectures (400 dpi PNG + PDF), results/15_final/diagrams_manifest.json
"""
import argparse
import os
import sys
from datetime import datetime, timezone

import numpy as np
import pandas as pd
import yaml

from agents import read_text
from evaluate_ids import COLORS, GRID, INK, MUTED, clean_axes, save_figure, setup_plot
from preprocess import read_json, write_json
from split_data import SPLITS, git, hardware, sha256_file

PROTOCOL, AGENTS, SPLIT_DIR, FIG = "configs/protocol.yaml", "configs/agents.yaml", "results/04_split_v2", "figures"
FILL = {"plain": "#ffffff", "agent": "#cce3fd", "rag": "#d6f3ec", "check": "#fde3d5"}


def box(ax, x, y, text, kind="plain", w=1.5, h=0.62, size=7.5):
    from matplotlib.patches import FancyBboxPatch
    ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h, boxstyle="round,pad=0,rounding_size=0.08", facecolor=FILL[kind],
                                edgecolor=MUTED, linewidth=0.8))
    ax.text(x, y, text, ha="center", va="center", fontsize=size, color=INK, linespacing=1.25)


def arrow(ax, a, b, curve=0.0, style="-"):
    ax.annotate("", xy=b, xytext=a, arrowprops={"arrowstyle": "-|>", "color": MUTED, "linewidth": 0.9, "linestyle": style, "shrinkA": 0,
                                                "shrinkB": 0, "mutation_scale": 8, "connectionstyle": f"arc3,rad={curve}"})


def canvas(plt, size, xlim, ylim):
    fig = plt.figure(figsize=size)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(*xlim)
    ax.set_ylim(*ylim)
    ax.axis("off")
    return fig, ax


def draw_pipeline(protocol, split):
    """F1: CSV -> split -> DL -> batch -> M0-M5 -> skor."""
    plt = setup_plot()
    fig, ax = canvas(plt, (7.2, 3.1), (0, 10), (-0.15, 4.2))
    agents, seeds = protocol["agents"], len(protocol["final_seeds"])
    reports, total = sum(agents["repeats"].values()), split["n_rows"].sum()
    pct = " / ".join(f"{p:.0f}" for p in split.set_index("split").loc[list(SPLITS), "actual_pct"])
    top = [f"{protocol['dataset']['name']} CSV\n(reduced, {protocol['dataset']['version']})", f"Audit, cleaning\n{total:,} rows",
           f"Grouped split\n{pct} %", "Preprocessing\nfit on train only", f"4 DL models\n× {seeds} seeds"]
    bottom = ["Selected checkpoint\n(by validation F1)", f"{protocol['alerts']['n_alerts']}-alert batch\n(no true labels)",
              f"M0–M5 reporting\n{reports} reports", "Coded reports,\nAI scoring (rubric)", "SRQS, claim support,\ncost, latency"]
    xs = [1, 3, 5, 7, 9]
    for row, y in ((top, 3.3), (bottom, 1.0)):
        for i, (x, text) in enumerate(zip(xs, row)):
            box(ax, x, y, text, "agent" if y == 1.0 and i == 2 else "plain", w=1.7, h=0.95)
            if i:
                arrow(ax, (x - 1.15, y), (x - 0.86, y))
    ax.plot([9, 9, 1, 1], [2.82, 2.15, 2.15, 1.75], color=MUTED, linewidth=0.9)
    arrow(ax, (1, 1.8), (1, 1.49))
    ax.text(0.15, 3.98, "Intrusion detection", fontsize=8.5, color=INK, fontweight="bold")
    ax.text(1.25, 1.68, "Alert reporting", fontsize=8.5, color=INK, fontweight="bold")
    box(ax, 5, 0.12, "RAG snapshot (M2, M4, M5)", "rag", w=2.1, h=0.36, size=7)
    arrow(ax, (5, 0.31), (5, 0.51))
    save_figure(plt, fig, f"{FIG}/F1_pipeline")


def draw_distribution(dist, classes):
    """F2: sekiz sınıfın train/val/test satır sayıları, log eksen."""
    plt = setup_plot()
    count = dist.pivot(index="class", columns="split", values="n_rows")
    if count.reindex(index=classes, columns=list(SPLITS)).isna().any(axis=None):
        sys.exit("[DUR] Split özetinde eksik sınıf var.")
    count = count.loc[count.sum(axis=1).sort_values(ascending=False).index]
    fig, ax = plt.subplots(figsize=(6.4, 3.4))
    y = np.arange(len(count))
    ax.hlines(y, count.min(axis=1), count.max(axis=1), color=GRID, linewidth=2)
    for i, (name, label) in enumerate(zip(SPLITS, ("Train", "Validation", "Test"))):
        shift = 0 if name == "train" else (-0.13 if name == "val" else 0.13)      # val ve test neredeyse eşit; üst üste binmesin
        ax.plot(count[name], y + shift, "os^"[i], color=COLORS[i], markersize=6, markeredgecolor="white", markeredgewidth=0.6, label=label)
    for j, (_, row) in enumerate(count.iterrows()):
        ax.annotate(f"{row['train']:,.0f}", (row["train"], j), xytext=(7, 0), textcoords="offset points", va="center", fontsize=7)
        ax.annotate(f"{row['val']:,.0f} / {row['test']:,.0f}", (row[["val", "test"]].min(), j), xytext=(-7, 0), textcoords="offset points",
                    va="center", ha="right", fontsize=7)
    ax.set_xscale("log")
    ax.set_xlim(count.to_numpy().min() / 6, count.to_numpy().max() * 3)
    ax.set_yticks(y, count.index)
    ax.invert_yaxis()
    ax.set_xlabel("Rows (log scale); left label: validation / test, right label: train")
    ax.grid(axis="x", color=GRID, linewidth=0.6)
    clean_axes(ax)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.16), ncol=3, frameon=False)
    fig.tight_layout()
    save_figure(plt, fig, f"{FIG}/F2_class_distribution")


def draw_architectures(config, names):
    """F8: her satır bir mimari; RAG ve Supervisor bağlantıları configs/agents.yaml'dan."""
    plt = setup_plot()
    fig, ax = canvas(plt, (7.2, 5.6), (0, 11.6), (-1.1, len(names) * 1.3 - 0.35))
    title = {"M0": "Rule-based", "M1": "Single LLM", "M2": "Single LLM + RAG", "M3": "Multi-agent", "M4": "Multi-agent + RAG",
             "M5": "Multi-agent + RAG\n+ Supervisor"}
    label = {"single": "Single LLM", "analyst": "Analyst", "remediator": "Remediator", "reporter": "Reporter"}
    for i, name in enumerate(names):
        arch, y = config[name], (len(names) - 1 - i) * 1.3
        steps = [label[s] for s in arch["steps"]] or ["Template"]
        xs = [5.2] if len(steps) == 1 else [3.8, 5.2, 6.6]
        ax.text(0, y + (0.2 if "\n" not in title[name] else 0.32), name, fontsize=9.5, fontweight="bold", va="center")
        ax.text(0, y - 0.14, title[name], fontsize=7.5, color=MUTED, va="center")
        nodes = [(2.4, "Alerts", "plain"), *((x, s, "agent" if arch["steps"] else "plain") for x, s in zip(xs, steps))]
        if arch["supervisor"]:
            nodes.append((8.2, "Supervisor", "check"))
        nodes.append((10.4, "Report", "plain"))
        for x, text, kind in nodes:
            box(ax, x, y, text, kind, w=1.12, h=0.42)
        for (a, _, _), (b, _, _) in zip(nodes, nodes[1:]):
            arrow(ax, (a + 0.57, y), (b - 0.57, y))
        if arch["rag"]:
            fed = xs + ([8.2] if arch["supervisor"] else [])               # kaynaklar her LLM çağrısına verilir (src/agents.py: run_llm)
            box(ax, (fed[0] + fed[-1]) / 2, y + 0.58, "RAG sources", "rag", w=fed[-1] - fed[0] + 1.12, h=0.3, size=7)
            for x in fed:
                arrow(ax, (x, y + 0.42), (x, y + 0.22))
        if arch["supervisor"]:
            arrow(ax, (8.2, y - 0.22), (6.6, y - 0.22), curve=-0.35, style="--")
            ax.text(7.4, y - 0.62, "at most one revision", ha="center", fontsize=7, color=MUTED)
    ax.text(0, -0.98, "Every LLM call also receives the original alert batch.", fontsize=7, color=MUTED)
    save_figure(plt, fig, f"{FIG}/F8_architectures")


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    argparse.ArgumentParser(description="Aşama 15 - F1, F2 ve F8 figürlerini üretir; veri satırı okumaz").parse_args()
    protocol, agents = yaml.safe_load(read_text(PROTOCOL)), yaml.safe_load(read_text(AGENTS))
    names = protocol["agents"]["architectures"]
    manifest = read_json(f"{SPLIT_DIR}/split_manifest.json")
    sources = [f"{SPLIT_DIR}/split_summary.csv", f"{SPLIT_DIR}/split_class_distribution.csv"]
    split, dist = (pd.read_csv(p) for p in sources)
    if split["n_rows"].sum() != manifest["n_rows_split"] or dist["n_rows"].sum() != manifest["n_rows_split"]:
        sys.exit("[DUR] Split özetlerindeki satır toplamı manifestteki değerle uyuşmuyor.")
    draw_pipeline(protocol, split)
    draw_distribution(dist, protocol["dataset"]["classes"])
    draw_architectures(agents["architectures"], names)
    created = datetime.now(timezone.utc)
    os.makedirs("results/15_final", exist_ok=True)
    write_json({"run_id": created.strftime("diagrams_%Y%m%dT%H%M%SZ"), "created_at_utc": created.isoformat(timespec="seconds"),
                "git_commit": git("rev-parse", "HEAD"), "split_hash": manifest["split_hash"], "seed": None,
                "inputs_sha256": {p: sha256_file(p) for p in [PROTOCOL, AGENTS, *sources, "src/make_diagrams.py"]}, "hardware": hardware()},
               "results/15_final/diagrams_manifest.json")
    print(f"[OK] {FIG}/F1_pipeline, F2_class_distribution, F8_architectures (.png + .pdf)")


if __name__ == "__main__":
    main()
