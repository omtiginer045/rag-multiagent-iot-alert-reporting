"""
Aşama 14 - rapor puanlarından mimari karşılaştırması (protokol Bölüm 13-14, Ek A-D)

Kullanım:
    python src/evaluate_reports.py

Girdi: commit edilmiş puan_ai.json + blind_key.json + 16 koşu kaydı. Puan DEĞİŞTİRMEZ; hesaplama kuralları configs/rubric.yaml -> rules.
Kod anahtarı burada açılır. Betik şu durumlarda DURUR: puan dosyası commit edilmemiş ya da birden fazla kez commit edilmiş; form, anahtar
ve puanlar aynı forma ait değil; rapor dosyası değişmiş; eksik puan var; yeniden hesaplanan toplam puan dosyasındakinden farklı.

Tanımlar:
  - İlk tekrar ana karşılaştırmadır. M1-M5 için üç tekrarın ortalaması ve örnek SD'si (ddof=1) ayrıca verilir; M0 tek değerdir.
  - Oranlar rapor başına hesaplanır, sonra ortalanır. Ham pay ve paydalar report_metrics.csv dosyasındadır.
  - Tek batch olduğu için anlamlılık testi yapılmaz. Bütün puanlar AI puanıdır; insan puanı ve uyum ölçüsü yoktur.

Çıktılar (results/14_eval/final/): claims.csv, review_scores.csv, report_metrics.csv, T2_quality.csv, T3_reliability.csv, contrasts.csv,
evaluation_report.md, evaluation_manifest.json; figures/: F9-F12 ve claim_verdicts (400 dpi PNG + PDF)
"""
import argparse
import sys
from datetime import datetime, timezone

import numpy as np
import pandas as pd
import yaml

from agents import read_text
from evaluate_ids import COLORS, DASHES, GRID, INK, MUTED, clean_axes, save_figure, setup_plot, when_free
from make_review_form import claims_of
from preprocess import read_json, write_json
from report import CVE, strings
from split_data import git, hardware, sha256_file

RUBRIC, PROTOCOL = "configs/rubric.yaml", "configs/protocol.yaml"
RUNS, OUT, FIG = "results/13_runs/final", "results/14_eval/final", "figures"
SCORES, KEY, MANIFEST = f"{OUT}/puan_ai.json", f"{OUT}/blind_key.json", f"{OUT}/form_manifest.json"
VERDICTS = ["supported", "unsupported", "contradicted", "not_verifiable"]
CRITERIA_EN = {"technical_correctness": "Technical correctness", "evidence_grounding": "Evidence grounding",
               "threat_intelligence": "Threat intelligence", "actionability": "Actionability", "completeness": "Completeness",
               "risk_assessment": "Risk assessment", "uncertainty_handling": "Uncertainty handling", "clarity": "Clarity"}
# T3 satırları: (sütun, ad, basamak)
T3 = [("hallucination_rate", "Hallucination rate", 3), ("contradiction_rate", "Contradiction rate", 3),
      ("supported_rate", "Supported claims / verifiable claims", 3), ("grounded_rate", "Claims with a supporting citation", 3),
      ("citation_accuracy", "Citation accuracy", 3), ("cve_validity", "CVE validity", 3), ("cve_relevance", "CVE relevance", 3),
      ("alert_coverage", "Alert coverage", 3), ("schema_validity", "Schema validity", 3),
      ("unsupported_correlation", "Unsupported correlation (count)", 2), ("latency_s", "Latency (s)", 1),
      ("total_tokens", "Total tokens", 0), ("cost_usd_estimated", "Cost (USD, estimated)", 4), ("llm_calls", "LLM calls", 1)]
# Protokol Bölüm 12'deki karşılaştırma çiftleri
CONTRASTS = [("M1", "M2", "RAG etkisi (tek ajan)"), ("M3", "M4", "RAG etkisi (çok ajan)"), ("M1", "M3", "Görev ayrımı (RAG yok)"),
             ("M2", "M4", "Görev ayrımı (RAG var)"), ("M4", "M5", "Supervisor etkisi")]
CONTRAST_COLS = ["srqs", "hallucination_rate", "citation_accuracy", "latency_s", "total_tokens"]


def ratio(a, b):
    return a / b if b else np.nan


def check_locked(path):
    """Puanlar anahtar açılmadan önce bir kez commit edilmiş ve sonra değişmemiş olmalı."""
    commits = (git("log", "--format=%H", "--", path) or "").split()
    if not commits or git("status", "--porcelain", "--", path) != "":
        sys.exit(f"[DUR] {path} commit edilmemiş ya da commit'ten sonra değişmiş.")
    if len(commits) > 1:
        sys.exit(f"[DUR] {path} birden fazla kez commit edilmiş ({len(commits)}). Anahtar açıldıktan sonra puan değiştirilmez.")
    return commits[0]


def load(architectures, repeats, rubric):
    scores, key, form = read_json(SCORES), read_json(KEY), read_json(MANIFEST)
    if not (scores["form_id"] == key["form_id"] == form["run_id"]) or sha256_file(KEY) != form["files"][KEY]:
        sys.exit("[DUR] Puan dosyası, kod anahtarı ve form kaydı birbirine uymuyor.")
    if sha256_file(RUBRIC) != form["config_sha256"][RUBRIC]:
        print("[UYARI] Rubrik dosyasının hash'i formdakinden farklı (yalnız satır sonu olabilir); ağırlıklar puan toplamlarıyla denetleniyor.")
    if not scores["complete"] or form["missing"] or form["not_scored"]:
        sys.exit("[DUR] Eksik puan ya da puanlanamayan koşu var; başarısız koşu tablosu ayrıca hazırlanmalı.")
    codes = {k["code"]: k for k in key["codes"]}
    expected = sorted((a, r) for a in architectures for r in range(1, repeats[a] + 1))
    if set(codes) != set(scores["reviews"]) or sorted((k["architecture"], k["repeat"]) for k in codes.values()) != expected:
        sys.exit("[DUR] Kodlar beklenen koşularla eşleşmiyor.")

    criteria, claims, marks, metrics = rubric["criteria"], [], [], []
    for code, k in codes.items():
        path, review = f"{RUNS}/reports/{k['run_id']}.json", scores["reviews"][code]
        rec, report = read_json(f"{RUNS}/runs/{k['run_id']}/record.json"), read_json(path)
        if not (sha256_file(path) == k["report_file_sha256"] == rec["report_sha256"]):
            sys.exit(f"[DUR] {path} puanlanan dosyadan farklı.")
        who = {"run_id": k["run_id"], "architecture": k["architecture"], "repeat": k["repeat"], "code": code}
        rows = claims_of(report)
        if [c["id"] for c in rows] != sorted(review["claims"]) or set(review["criteria"]) != {c["key"] for c in criteria}:
            sys.exit(f"[DUR] {code}: iddia ya da kriter eksik.")
        for c in rows:
            v = review["claims"][c["id"]]
            if v["verdict"] not in VERDICTS or set(v["cites"]) != set(c["evidence"]) | set(c["sources"]):
                sys.exit(f"[DUR] {code}/{c['id']}: karar ya da atıf listesi raporla uyuşmuyor.")
            cites = list(v["cites"].values())
            claims.append({**who, "claim_id": c["id"], "unit": c["unit"], "alert_id": c["alert"], "verdict": v["verdict"],
                           "citations": len(cites), "citations_supporting": cites.count("yes"), "text": c["text"], "note": v["note"]})
        mine = pd.DataFrame(claims[-len(rows):])
        for c in criteria:
            s = review["criteria"][c["key"]]
            if s["score"] not in range(6):
                sys.exit(f"[DUR] {code}/{c['key']}: puan 0-5 arasında değil.")
            marks.append({**who, "criterion": c["key"], "weight": c["weight"], "score": s["score"], "note": s["note"]})

        n = mine["verdict"].value_counts().reindex(VERDICTS, fill_value=0)
        checkable = int(n["supported"] + n["unsupported"] + n["contradicted"])
        found = [f["type"] for f in rec["check"]["findings"]]
        lost = {f["alert_id"] for f in rec["check"]["findings"] if f["type"] in ("alert_coverage", "prediction_changed", "probability_changed")}
        general = {x: v for x, v in report.items() if x != "alert_analyses"}
        n_cve = sum(len({c for t in strings(part) for c in CVE.findall(t)}) for part in [*report["alert_analyses"], general])
        cve = mine[mine["unit"] == "cve"]
        related = report["incident_correlation"]["status"] == "supported"
        bad_link = related and mine.loc[mine["unit"] == "correlation", "verdict"].isin(["unsupported", "contradicted"]).any()
        n_alerts = len(report["alert_analyses"])
        row = {**who, "srqs": sum(c["weight"] * review["criteria"][c["key"]]["score"] / 5 for c in criteria),
               "srqs_equal_weights": np.mean([review["criteria"][c["key"]]["score"] for c in criteria]) * 20,
               **{x: int(n[x]) for x in VERDICTS}, "verifiable_claims": checkable,
               "grounded_claims": int(((mine["citations_supporting"] > 0) & (mine["verdict"] != "not_verifiable")).sum()),
               "citations": int(mine["citations"].sum()), "citations_supporting": int(mine["citations_supporting"].sum()),
               "cve_total": n_cve, "cve_in_retrieved_source": n_cve - found.count("cve_not_retrieved"), "cve_claims": len(cve),
               "alerts_correct": n_alerts - len(lost), "alerts": n_alerts, "schema_validity": float(rec["check"]["schema_valid"]),
               "unsupported_correlation": int(bad_link), "automatic_findings": len(found), "words": rec["check"]["words"],
               "latency_s": rec["latency_s"], "wait_s": rec["wait_s"],
               "total_tokens": sum(rec["tokens"][t] for t in ("input", "output", "thought")), "cost_usd_estimated": rec["cost_usd_estimated"],
               "llm_calls": rec["calls"], "revised": rec.get("revised")}
        row |= {"hallucination_rate": ratio(row["unsupported"], checkable), "contradiction_rate": ratio(row["contradicted"], checkable),
                "supported_rate": ratio(row["supported"], checkable), "grounded_rate": ratio(row["grounded_claims"], checkable),
                "citation_accuracy": ratio(row["citations_supporting"], row["citations"]),
                "cve_validity": ratio(row["cve_in_retrieved_source"], n_cve),
                "cve_relevance": ratio(int((cve["verdict"] == "supported").sum()), len(cve)), "alert_coverage": ratio(row["alerts_correct"], n_alerts)}
        old = scores["summary"][code]
        if abs(old["srqs"] - row["srqs"]) > 0.05 or any(old[x] != row[x] for x in VERDICTS):
            sys.exit(f"[DUR] {code}: yeniden hesaplanan toplam, puan dosyasındakinden farklı.")
        metrics.append(row)
    sort = lambda rows, *more: pd.DataFrame(rows).sort_values(["architecture", "repeat", *more], kind="stable").reset_index(drop=True)
    return scores, sort(claims, "claim_id"), sort(marks), sort(metrics)


# ----------------------------------------------------------------------------- tablolar
def cell(values, digits):
    v = np.asarray(values, dtype=float)
    if np.isnan(v).any():
        return "N/A"
    return f"{v.mean():.{digits}f}" + (f" ± {v.std(ddof=1):.{digits}f}" if len(v) > 1 else "")


def quality_table(marks, metrics, names, criteria):
    pick = lambda d, a, col: d.loc[d["architecture"] == a, col]
    rows = [{"Kriter": CRITERIA_EN[c["key"]], **{a: cell(pick(marks[marks["criterion"] == c["key"]], a, "score"), 2) for a in names}}
            for c in criteria]
    rows += [{"Kriter": label, **{a: cell(pick(metrics, a, col), 1) for a in names}}
             for col, label in (("srqs", "SRQS (0-100)"), ("srqs_equal_weights", "SRQS, equal weights"))]
    return pd.DataFrame(rows)


def reliability_table(metrics, names):
    return pd.DataFrame([{"Metrik": label, **{a: cell(metrics.loc[metrics["architecture"] == a, col], d) for a in names}}
                         for col, label, d in T3])


def contrast_table(metrics):
    first = metrics[metrics["repeat"] == 1].set_index("architecture")
    mean = metrics.groupby("architecture")[CONTRAST_COLS].mean()
    return pd.DataFrame([{"comparison": f"{b} - {a}", "effect": label, **{f"{c}_first": first.loc[b, c] - first.loc[a, c] for c in CONTRAST_COLS},
                          **{f"{c}_mean": mean.loc[b, c] - mean.loc[a, c] for c in CONTRAST_COLS}} for a, b, label in CONTRASTS])


def markdown(df):
    line = lambda cells: "| " + " | ".join(str(c) for c in cells) + " |"
    return [line(df.columns), "|" + "---|" * len(df.columns), *(line(r) for r in df.itertuples(index=False))]


def write_report(path, run_id, scores, metrics, marks, names, criteria, t2, t3, contrasts):
    first = metrics[metrics["repeat"] == 1]
    show = contrasts[["comparison", "effect"]].copy()
    show.columns = ["Fark", "Neyi gösterir?"]
    for col, label, fmt in (("srqs", "SRQS", "{:+.1f}"), ("hallucination_rate", "Desteksiz iddia oranı", "{:+.3f}"),
                            ("citation_accuracy", "Doğru atıf oranı", "{:+.3f}"), ("total_tokens", "Token", "{:+,.0f}")):
        show[label] = [f"{fmt.format(a)} / {fmt.format(b)}" for a, b in zip(contrasts[f"{col}_first"], contrasts[f"{col}_mean"])]
    counts = metrics[["architecture", "repeat", "code", "srqs", "supported", "unsupported", "contradicted", "not_verifiable",
                      "citations_supporting", "citations", "alerts_correct", "alerts", "automatic_findings"]].copy()
    counts["srqs"] = counts["srqs"].map("{:.1f}".format)
    lines = ["# Aşama 14 — Mimari karşılaştırması", "", f"Run: `{run_id}` · Form: `{scores['form_id']}` · Değerlendirici: `{scores['reviewer']}` (yapay zekâ)",
             "", "> Bütün kalite puanları **AI puanıdır**. İnsan puanı ve değerlendiriciler arası uyum (kappa) yoktur: N/A.",
             f"> {scores['blind_note']}", "> Tek batch (7 kayıt) kullanıldı; anlamlılık testi yapılmadı, sonuçlar betimleyicidir.", "",
             "## Ana karşılaştırma: ilk tekrar", "", *markdown(quality_table(marks[marks["repeat"] == 1], first, names, criteria)), "",
             *markdown(reliability_table(first, names)), "",
             "## T2. Rapor kalitesi (M0 tek ölçüm; M1–M5 üç tekrarın ortalaması ± SD)", "", *markdown(t2), "",
             "## T3. Güvenilirlik ve verimlilik (M0 tek ölçüm; M1–M5 üç tekrarın ortalaması ± SD)", "", *markdown(t3), "",
             "CVE satırları, raporlarda hiç CVE yoksa N/A'dır. Maliyet, ücretli tarifeye göre tahmindir; ücretsiz katman kullanıldı.", "",
             "## Karşılaştırma çiftleri (ilk tekrar farkı / üç tekrar ortalamasının farkı)", "", *markdown(show), "",
             "Çağrı ve token sayısı da mimariyle birlikte değişir; bu yüzden farklar yalnız RAG'a ya da görev ayrımına bağlanamaz.", "",
             "## Ham sayılar (rapor başına)", "", *markdown(counts), "",
             "Şablon rapor (M0) ölçümleri yorumlamadığı için desteksiz iddia üretmez; düşük oranı tek başına üstünlük sayılmaz.",
             "Başarısız ya da şemaya uymayan final koşusu yoktur; bu yüzden cezalı analiz ana tabloyla aynıdır.", ""]
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(lines))


# ----------------------------------------------------------------------------- figürler
def draw_heatmap(marks, names, criteria):
    """F9: 8 kriter x 6 mimari, tekrar ortalaması."""
    from matplotlib.colors import LinearSegmentedColormap
    plt = setup_plot()
    keys = [c["key"] for c in criteria]
    grid = marks.pivot_table(index="criterion", columns="architecture", values="score", aggfunc="mean").loc[keys, names].to_numpy()
    fig, ax = plt.subplots(figsize=(6, 3.6))
    image = ax.imshow(grid, cmap=LinearSegmentedColormap.from_list("blue", ["#ffffff", COLORS[0], "#0b3a73"]), vmin=0, vmax=5, aspect="auto")
    for (i, j), v in np.ndenumerate(grid):
        ax.text(j, i, f"{v:.1f}", ha="center", va="center", fontsize=8, color="white" if v >= 2.4 else INK)
    ax.set_xticks(range(len(names)), names)
    ax.set_yticks(range(len(keys)), [f"{CRITERIA_EN[c['key']]} ({c['weight']}%)" for c in criteria])
    ax.set_xticks(np.arange(len(names) + 1) - 0.5, minor=True)
    ax.set_yticks(np.arange(len(keys) + 1) - 0.5, minor=True)
    ax.grid(which="minor", color="white", linewidth=2)
    ax.tick_params(which="both", length=0)
    ax.spines[:].set_visible(False)
    bar = fig.colorbar(image, ax=ax, ticks=range(6), pad=0.02)
    bar.outline.set_visible(False)
    bar.set_label("AI-assigned score (0–5)", color=MUTED)
    ax.set_xlabel("Architecture (M0: one run; M1–M5: mean of three runs)")
    fig.tight_layout()
    save_figure(plt, fig, f"{FIG}/F9_criteria_heatmap")


def draw_metrics(metrics, names):
    """F10: tekrar noktaları, ilk tekrar (ana karşılaştırma) ve ortalama ± SD."""
    from matplotlib.lines import Line2D
    plt = setup_plot()
    fig, axes = plt.subplots(1, 3, figsize=(7.2, 3.2), sharey=True)
    for ax, (col, title, digits, limits) in zip(axes, (("srqs", "SRQS (0–100)", 1, (0, 100)),
                                                       ("hallucination_rate", "Unsupported claim rate\n(lower is better)", 3, (0, 0.5)),
                                                       ("alert_coverage", "Alert coverage", 2, (0, 1.1)))):
        for i, name in enumerate(names):
            d = metrics[metrics["architecture"] == name]
            v = d[col].to_numpy(dtype=float)
            if len(v) > 1:
                ax.plot(v[1:], np.full(len(v) - 1, i + 0.22), "o", color=COLORS[0], alpha=0.4, markersize=3.5, markeredgewidth=0)
                ax.plot(v[0], i + 0.22, "D", markerfacecolor="white", markeredgecolor=COLORS[0], markersize=3.5, markeredgewidth=0.9)
                ax.errorbar(v.mean(), i, xerr=v.std(ddof=1), fmt="o", color=COLORS[0], markersize=5, capsize=2.5, linewidth=1.2)
            else:
                ax.plot(v, [i], "D", markerfacecolor="white", markeredgecolor=COLORS[0], markersize=5, markeredgewidth=1.2)
            ax.annotate(cell(v, digits), (v.mean(), i), xytext=(0, 6), textcoords="offset points", ha="center", fontsize=6.5)
        ax.set_title(title, loc="left", fontsize=8.5, color=INK)
        ax.set_yticks(range(len(names)), names)
        ax.set_ylim(len(names) - 0.5, -0.7)
        ax.set_xlim(min(limits[0], 0) - 0.04 * limits[1], max(limits[1], 1.1 * metrics[col].max()))
        ax.locator_params(axis="x", nbins=5)
        ax.grid(axis="x", color=GRID, linewidth=0.6)
        clean_axes(ax)
    marks = [Line2D([], [], marker="o", color=COLORS[0], markersize=5, linewidth=1.2, label="Mean ± SD (3 runs)"),
             Line2D([], [], marker="D", markerfacecolor="white", markeredgecolor=COLORS[0], linestyle="", markersize=4, label="First run (main comparison)"),
             Line2D([], [], marker="o", color=COLORS[0], alpha=0.4, linestyle="", markersize=3.5, markeredgewidth=0, label="Other runs")]
    fig.tight_layout()
    fig.legend(handles=marks, loc="upper center", bbox_to_anchor=(0.5, 0.02), ncol=3, frameon=False, fontsize=7.5)
    save_figure(plt, fig, f"{FIG}/F10_report_metrics")


def draw_tradeoff(metrics, names):
    """F11: kalite - maliyet ve kalite - süre; mimari adı doğrudan noktanın yanında."""
    plt = setup_plot()
    fig, axes = plt.subplots(1, 2, figsize=(7.2, 3.2), sharey=True)
    for ax, (col, label, scale) in zip(axes, (("cost_usd_estimated", "Estimated cost per report (US cents)", 100), ("latency_s", "Latency per report (s)", 1))):
        for name in names:
            d = metrics[metrics["architecture"] == name]
            x, y = d[col].to_numpy(dtype=float) * scale, d["srqs"].to_numpy(dtype=float)
            if len(x) > 1:
                ax.plot(x, y, "o", color=COLORS[0], alpha=0.35, markersize=3.5, markeredgewidth=0)
            ax.plot(x.mean(), y.mean(), "o", color=COLORS[0], markersize=8, markeredgecolor="white", markeredgewidth=1)
            left = name == "M3"                                             # sağında M4'ün noktası var
            ax.annotate(name, (x.mean(), y.mean()), xytext=(-6 if left else 6, 5), textcoords="offset points", ha="right" if left else "left",
                        fontsize=8.5, fontweight="bold")
        ax.set_xlabel(label)
        ax.margins(x=0.1, y=0.15)
        ax.grid(color=GRID, linewidth=0.6)
        clean_axes(ax)
    axes[0].set_ylabel("SRQS (0–100, AI-scored)")
    fig.text(0.5, -0.02, "Large points: mean per architecture; small points: single runs. Upper left is better.", ha="center", fontsize=7.5, color=MUTED)
    fig.tight_layout()
    save_figure(plt, fig, f"{FIG}/F11_quality_cost_latency")


def draw_radar(marks, names, criteria):
    """F12: aynı eksen sırası ve 0-5 ölçeğiyle iki panel (M0-M2, M3-M5)."""
    plt = setup_plot()
    keys = [c["key"] for c in criteria]
    grid = marks.pivot_table(index="criterion", columns="architecture", values="score", aggfunc="mean").loc[keys]
    angle = np.linspace(0, 2 * np.pi, len(keys), endpoint=False)
    fig, axes = plt.subplots(1, 2, figsize=(7.2, 3.5), subplot_kw={"projection": "polar"})
    for ax, group in zip(axes, (names[:3], names[3:])):
        for i, name in enumerate(group):
            v = grid[name].to_numpy()
            ax.plot(np.append(angle, 0), np.append(v, v[0]), color=COLORS[i], linestyle=DASHES[i], linewidth=1.6, marker="os^"[i], markersize=3.5, label=name)
        ax.set_theta_offset(np.pi / 2)
        ax.set_theta_direction(-1)
        ax.set_ylim(0, 5)
        ax.set_yticks(range(1, 6), [str(t) for t in range(1, 6)], fontsize=7)
        ax.set_rlabel_position(22.5)
        ax.set_xticks(angle, [""] * len(keys))
        for t, k in zip(angle, keys):                                       # etiketler halkanın dışına, bulundukları yöne hizalanır
            side, up = np.sin(t), np.cos(t)
            ax.text(t, 5.3, CRITERIA_EN[k].replace(" ", "\n"), fontsize=7.5, color=INK, linespacing=1.15,
                    ha="center" if abs(side) < 0.1 else ("left" if side > 0 else "right"),
                    va="center" if abs(up) < 0.1 else ("bottom" if up > 0 else "top"))
        ax.grid(color=GRID, linewidth=0.7)
        ax.spines["polar"].set_color(GRID)
        ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.12), ncol=3, frameon=False, fontsize=8.5)
    fig.text(0.5, -0.03, "AI-assigned scores (0–5). M0: one run; M1–M5: mean of three runs.", ha="center", fontsize=7.5, color=MUTED)
    fig.tight_layout(w_pad=1.5)
    save_figure(plt, fig, f"{FIG}/F12_radar")


def draw_verdicts(metrics, names):
    """Hata kategorileri: doğrulanabilir iddiaların kararlara dağılımı (tekrarların toplamı)."""
    plt = setup_plot()
    total = metrics.groupby("architecture")[VERDICTS[:3]].sum().loc[names]
    share = 100 * total.div(total.sum(axis=1), axis=0)
    fig, ax = plt.subplots(figsize=(6.4, 2.8))
    left = np.zeros(len(names))
    for col, label, color, hatch in ((VERDICTS[0], "Supported", COLORS[0], None), (VERDICTS[1], "Unsupported", COLORS[1], "////"),
                                     (VERDICTS[2], "Contradicted by the alert", INK, None)):
        ax.barh(range(len(names)), share[col], left=left, height=0.6, color=color, edgecolor="white", linewidth=1.2, hatch=hatch, label=label)
        left += share[col].to_numpy()
    for i, name in enumerate(names):
        t = total.loc[name]
        ax.text(101, i, f"{t[VERDICTS[0]]} / {t[VERDICTS[1]]} / {t[VERDICTS[2]]}", va="center", fontsize=7.5)
    ax.text(101, -0.75, "Claims", fontsize=7.5, color=MUTED)
    ax.set_yticks(range(len(names)), names)
    ax.set_ylim(len(names) - 0.5, -0.9)
    ax.set_xlim(0, 100)
    ax.set_xlabel("Share of verifiable claims (%); all runs of each architecture combined")
    clean_axes(ax)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.2), ncol=3, frameon=False, fontsize=7.5)
    fig.tight_layout()
    save_figure(plt, fig, f"{FIG}/claim_verdicts")


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    argparse.ArgumentParser(description="Aşama 14 - AI puanlarını mimarilere göre tablolara ve figürlere çevirir; puan değiştirmez").parse_args()
    lock = check_locked(SCORES)
    check_locked(KEY)
    rubric, protocol = yaml.safe_load(read_text(RUBRIC)), yaml.safe_load(read_text(PROTOCOL))["agents"]
    names, criteria = protocol["architectures"], rubric["criteria"]
    scores, claims, marks, metrics = load(names, protocol["repeats"], rubric)
    created = datetime.now(timezone.utc)
    run_id = created.strftime("report_eval_%Y%m%dT%H%M%SZ")

    t2, t3, contrasts = quality_table(marks, metrics, names, criteria), reliability_table(metrics, names), contrast_table(metrics)
    tables = {"claims": claims, "review_scores": marks, "report_metrics": metrics, "T2_quality": t2, "T3_reliability": t3, "contrasts": contrasts}
    for name, df in tables.items():
        when_free(lambda path: df.to_csv(path, index=False, encoding="utf-8-sig", lineterminator="\n"), f"{OUT}/{name}.csv")
    write_report(f"{OUT}/evaluation_report.md", run_id, scores, metrics, marks, names, criteria, t2, t3, contrasts)
    draw_heatmap(marks, names, criteria)
    draw_metrics(metrics, names)
    draw_tradeoff(metrics, names)
    draw_radar(marks, names, criteria)
    draw_verdicts(metrics, names)

    inputs = [SCORES, KEY, MANIFEST, RUBRIC, PROTOCOL, "src/evaluate_reports.py"]
    files = [f"{OUT}/{n}.csv" for n in tables] + [f"{OUT}/evaluation_report.md"]
    write_json({"run_id": run_id, "created_at_utc": created.isoformat(timespec="seconds"), "git_commit": git("rev-parse", "HEAD"),
                "scores_locked_in_commit": lock, "form_id": scores["form_id"], "reviewer": scores["reviewer"], "reviewer_type": scores["reviewer_type"],
                "order_seed": rubric["form"]["order_seed"], "reports": len(metrics), "claims": len(claims), "inputs_sha256": {p: sha256_file(p) for p in inputs},
                "files": {p: sha256_file(p) for p in files}, "hardware": hardware()}, f"{OUT}/evaluation_manifest.json")

    print(f"[OK] {len(metrics)} rapor, {len(claims)} iddia · {OUT}/evaluation_report.md\n\nT2 (AI puanı; ortalama ± SD)")
    print(t2.to_string(index=False), "\n\nT3 (ortalama ± SD)")
    print(t3.to_string(index=False), "\n\nİlk tekrar (ana karşılaştırma)")
    print(metrics[metrics["repeat"] == 1][["architecture", "code", "srqs", "hallucination_rate", "citation_accuracy"]].round(3).to_string(index=False))


if __name__ == "__main__":
    main()
