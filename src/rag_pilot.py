"""
Aşama 11 - retrieval pilotu (protokol Bölüm 11)

Kural: results/11_rag/retrieval_rule.md. Yalnız pilot (validation) alert'leri kullanılır; final alert ve gold dosyaları okunmaz.

Kullanım (sırayla):
    python src/rag_pilot.py            # dört ayarla arama yapar, puanlanacak parça havuzunu hazırlar
    python src/rag_pilot.py --judge    # parçaları tek tek gösterir, puanı (0/1/2) sorar; q ile çıkılır, kaldığı yerden devam eder
    python src/rag_pilot.py --score    # bütün puanlar verildikten sonra ayarı kurala göre seçer

Çıktılar (results/11_rag/pilot/):
    retrievals.csv, pool_manifest.json    arama sonuçları
    judgments.csv                         öğrencinin puanları
    choice.json, pilot_report.md          seçilen ayar
"""
import argparse
import csv
import hashlib
import itertools
import json
import os
import random
import sys
import textwrap
import time
from datetime import datetime, timezone

import numpy as np
import pandas as pd
import yaml

from preprocess import read_json, write_json
from retrieval import INDEX_MANIFEST, Retriever, build_queries, describe_observed, load_model
from split_data import git, hardware, sha256_file

OUT_DIR = "results/11_rag/pilot"
RULE = "results/11_rag/retrieval_rule.md"
ALERTS = "results/10_alerts/pilot_alerts_batch.json"
ALERT_MANIFEST = "results/10_alerts/pilot_alert_manifest.json"
HITS, POOL, JUDGMENTS, CHOICE = (f"{OUT_DIR}/{n}" for n in ("retrievals.csv", "pool_manifest.json", "judgments.csv", "choice.json"))
DEPTH = 5


def run_info(cfg_bytes):
    now = datetime.now(timezone.utc)
    return now, {"created_at_utc": now.isoformat(timespec="seconds"), "git_commit": git("rev-parse", "HEAD"),
                 "git_dirty_tracked": bool(git("status", "--porcelain", "--untracked-files=no")),
                 "config_sha256": hashlib.sha256(cfg_bytes).hexdigest(), "rule_git_blob": git("hash-object", RULE)}


def load_alerts():
    batch, man = read_json(ALERTS), read_json(ALERT_MANIFEST)
    if sha256_file(ALERTS) != man["files"][ALERTS] or man["kind"] != "pilot":
        sys.exit(f"[DUR] {ALERTS} manifestten farklı ya da pilot batch değil.")
    return batch["alerts"]


def search_all(cfg, cfg_bytes):
    if os.path.exists(POOL):
        sys.exit(f"[DUR] {POOL} zaten var; pilot araması bir kez yapılır. Sıradaki adım: --judge")
    needed = (RULE, "configs/rag.yaml", "src/retrieval.py", "src/rag_pilot.py", INDEX_MANIFEST)
    problems = [f"commit edilmemiş dosya: {p}" for p in needed if not git("ls-files", p)]
    if git("status", "--porcelain", "--untracked-files=no") != "":
        problems.append("commit edilmemiş değişiklik var")
    if problems:
        sys.exit("[DUR] Kural ve ayarlar aramadan önce commit edilmeli:\n  - " + "\n  - ".join(problems))
    t0, rt, alerts, model = time.time(), cfg["retrieval"], load_alerts(), load_model(cfg)
    rows = []
    for size in rt["candidates"]["chunk_size"]:
        r = Retriever(cfg, size, model)
        for mode, a in itertools.product(rt["candidates"]["query_mode"], alerts):
            t = time.perf_counter()
            hits = r.search(a, mode, DEPTH)
            ms = (time.perf_counter() - t) * 1000
            if len(hits) != DEPTH:
                sys.exit(f"[DUR] {a['alert_id']}: {DEPTH} parça bulunamadı.")
            for h in hits:
                c = h["chunk"]
                rows.append({"chunk_size": size, "query_mode": mode, "alert_id": a["alert_id"], "rank": h["rank"], "score": h["score"],
                             "query_no": h["query_no"], "chunk_id": c["chunk_id"], "title": c["title"], "section": c["section"],
                             "tokens": c["tokens"], "text_sha256": hashlib.sha256(c["text"].encode("utf-8")).hexdigest(),
                             "retrieval_ms": round(ms, 1)})
    hits = pd.DataFrame(rows)
    # Aynı metin farklı boyutlardan gelirse bir kez puanlanır; sıra alert içinde karıştırılır
    rng, pool = random.Random(rt["shuffle_seed"]), []
    for a in alerts:
        items = hits[hits["alert_id"] == a["alert_id"]].drop_duplicates("text_sha256").sort_values("text_sha256")
        items = items[["alert_id", "chunk_size", "chunk_id", "text_sha256"]].to_dict("records")
        rng.shuffle(items)
        pool += items
    os.makedirs(OUT_DIR, exist_ok=True)
    hits.to_csv(HITS, index=False, encoding="utf-8", lineterminator="\n")
    now, info = run_info(cfg_bytes)
    write_json({"run_id": now.strftime("rag_pilot_%Y%m%dT%H%M%SZ"), **info, "seed": rt["shuffle_seed"],
                "index_run_id": read_json(INDEX_MANIFEST)["run_id"], "alerts_sha256": sha256_file(ALERTS), "depth": DEPTH,
                "retrievals_sha256": sha256_file(HITS),
                "queries": {m: {a["alert_id"]: build_queries(a, m, rt) for a in alerts} for m in rt["candidates"]["query_mode"]},
                "pool": pool, "hardware": hardware(), "elapsed_s": round(time.time() - t0, 1)}, POOL)
    # Sonuçlar bilerek yazdırılmaz: puanlayan kişi hangi ayarın neyi getirdiğini görmesin
    print(f"[OK] {len(pool)} parça puanlanacak ({len(alerts)} alert). Sıradaki adım: python src/rag_pilot.py --judge ({time.time() - t0:.0f} sn)")


def load_pool(cfg):
    man = read_json(POOL)
    if git("hash-object", RULE) != man["rule_git_blob"] or sha256_file(HITS) != man["retrievals_sha256"]:
        sys.exit("[DUR] Kural ya da arama sonuçları pilot aramasından sonra değişmiş.")
    done = {}
    if os.path.exists(JUDGMENTS):
        with open(JUDGMENTS, encoding="utf-8", newline="") as f:
            done = {(r["alert_id"], r["text_sha256"]): int(r["relevance"]) for r in csv.DictReader(f)}
    return man, done


def judge(cfg):
    man, done = load_pool(cfg)
    if os.path.exists(CHOICE):
        sys.exit("[DUR] Seçim yapılmış; puanlar artık değiştirilmez.")
    alerts, rt = {a["alert_id"]: a for a in load_alerts()}, cfg["retrieval"]
    texts = {}
    for i in read_json(INDEX_MANIFEST)["indexes"]:
        if sha256_file(f"{i['folder']}/chunks.jsonl") != i["chunks_sha256"]:
            sys.exit(f"[DUR] {i['folder']}/chunks.jsonl manifestten farklı.")
        with open(f"{i['folder']}/chunks.jsonl", encoding="utf-8") as f:
            texts.update({(i["chunk_size"], c["chunk_id"]): c for c in map(json.loads, f)})
    pool, new = man["pool"], not os.path.exists(JUDGMENTS)
    with open(JUDGMENTS, "a", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        if new:
            w.writerow(["alert_id", "chunk_id", "text_sha256", "relevance", "judged_at_utc"])
        for n, item in enumerate(pool, 1):
            key = (item["alert_id"], item["text_sha256"])
            if key in done:
                continue
            a, c = alerts[item["alert_id"]], texts[(item["chunk_size"], item["chunk_id"])]
            print("\n" + "=" * 110)
            print(f"[{n}/{len(pool)}]  {a['alert_id']}  ·  Tahmin: {a['predicted_class']}  ·  {describe_observed(a, rt)}")
            print("-" * 110)
            print(f"{c['title']}  |  {c['section']}\n")
            print("\n".join(textwrap.fill(line, 110) for line in c["text"].split("\n")))
            print("-" * 110)
            print("2 = tahmini/gözlemi açıklar ya da uygulanabilir savunma verir · 1 = ilgili ama genel · 0 = ilgisiz · q = çık")
            while (answer := input("Puan: ").strip().lower()) not in ("0", "1", "2", "q"):
                print("Yalnız 0, 1, 2 ya da q yaz.")
            if answer == "q":
                print(f"Kaydedildi: {len(done)}/{len(pool)}. Aynı komutla kaldığın yerden devam edebilirsin.")
                return
            w.writerow([*key[:1], item["chunk_id"], key[1], answer, datetime.now(timezone.utc).isoformat(timespec="seconds")])
            f.flush()
            done[key] = int(answer)
    print(f"\n[OK] {len(done)}/{len(pool)} parça puanlandı. Sıradaki adım: python src/rag_pilot.py --score")


def dcg(gains):
    return sum((2 ** g - 1) / np.log2(i + 2) for i, g in enumerate(gains))


def score(cfg, cfg_bytes):
    man, done = load_pool(cfg)
    if os.path.exists(CHOICE):
        sys.exit(f"[DUR] {CHOICE} zaten var; seçim bir kez yapılır.")
    left = [p for p in man["pool"] if (p["alert_id"], p["text_sha256"]) not in done]
    if left:
        sys.exit(f"[DUR] {len(left)} parça puanlanmamış. Önce: python src/rag_pilot.py --judge")
    rt = cfg["retrieval"]
    hits = pd.read_csv(HITS)
    hits["relevance"] = [done[k] for k in zip(hits["alert_id"], hits["text_sha256"])]
    ideal = {a: dcg(sorted((g for (x, _), g in done.items() if x == a), reverse=True)[:DEPTH]) for a in hits["alert_id"].unique()}
    # Havuzunda hiç ilgili parça olmayan alert bütün ayarlarda 0 alır; dışlanmaz
    per_alert = [{"chunk_size": s, "query_mode": m, "alert_id": a, "ndcg5": dcg(g.sort_values("rank")["relevance"]) / ideal[a] if ideal[a] else 0.0}
                 for (s, m, a), g in hits.groupby(["chunk_size", "query_mode", "alert_id"])]
    keys = ["chunk_size", "query_mode"]
    table = pd.DataFrame(per_alert).groupby(keys)["ndcg5"].mean().reset_index()
    extra = hits.groupby(keys).apply(lambda g: pd.Series({
        "precision5": (g["relevance"] >= 1).mean(), "mean_relevance": g["relevance"].mean(),
        "relevant_rank45": (g.loc[g["rank"] >= 4, "relevance"] >= 1).mean(),
        "mean_context_tokens": g.groupby("alert_id")["tokens"].sum().mean()}), include_groups=False).reset_index()
    table = table.merge(extra, on=keys)
    close = table[table["ndcg5"] > table["ndcg5"].max() - rt["tie_margin"]]
    best = min(close.to_dict("records"), key=lambda r: (r["query_mode"] != rt["prefer"]["query_mode"],
                                                        r["chunk_size"] != rt["prefer"]["chunk_size"]))
    k = 5 if best["relevant_rank45"] >= 0.5 else 3
    chosen = {"chunk_size": int(best["chunk_size"]), "query_mode": best["query_mode"], "k": k}
    now, info = run_info(cfg_bytes)
    run_id = now.strftime("rag_choice_%Y%m%dT%H%M%SZ")
    counts = pd.Series(list(done.values())).value_counts()
    lines = ["# Aşama 11 - retrieval pilotu", "", f"Run `{run_id}` · arama `{man['run_id']}` · {len(done)} yargı "
             f"(2: {counts.get(2, 0)}, 1: {counts.get(1, 0)}, 0: {counts.get(0, 0)})", "",
             "| Boyut | Sorgu | nDCG@5 | İlgili oranı (ilk 5) | Ortalama puan | 4-5. sırada ilgili | Alert başına token |", "|---|---|---|---|---|---|---|",
             *(f"| {r.chunk_size} | {r.query_mode} | {r.ndcg5:.3f} | {r.precision5:.2f} | {r.mean_relevance:.2f} | {r.relevant_rank45:.2f} | {r.mean_context_tokens:.0f} |"
               for r in table.itertuples()),
             "", f"**Seçilen:** boyut {chosen['chunk_size']}, `{chosen['query_mode']}`, k = {k} (kural: `{RULE}`)", "",
             "Alert başına nDCG@5:", "", pd.DataFrame(per_alert).pivot(index="alert_id", columns=keys[::-1], values="ndcg5").round(3)
             .set_axis([f"{m} {s}" for m, s in pd.DataFrame(per_alert).pivot(index="alert_id", columns=keys[::-1], values="ndcg5").columns], axis=1)
             .to_markdown(), ""]
    with open(f"{OUT_DIR}/pilot_report.md", "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(lines))
    write_json({"run_id": run_id, **info, "pilot_run_id": man["run_id"], "judgments_sha256": sha256_file(JUDGMENTS),
                "selected": chosen, "table": table.round(6).to_dict("records")}, CHOICE)
    print("\n".join(lines[2:]))
    print(f"[OK] {OUT_DIR}/pilot_report.md ve {CHOICE} yazıldı.")


def main():
    sys.stdout.reconfigure(encoding="utf-8", line_buffering=True)
    ap = argparse.ArgumentParser(description="Aşama 11 - retrieval ayarlarını pilot alert'lerle seçer")
    ap.add_argument("--config", default="configs/rag.yaml")
    step = ap.add_mutually_exclusive_group()
    step.add_argument("--judge", action="store_true", help="Parçaları tek tek gösterir ve puanı sorar.")
    step.add_argument("--score", action="store_true", help="Puanlar tamamlanınca ayarı kurala göre seçer.")
    args = ap.parse_args()
    with open(args.config, "rb") as f:
        cfg_bytes = f.read()
    cfg = yaml.safe_load(cfg_bytes.decode("utf-8"))
    if args.judge:
        judge(cfg)
    elif args.score:
        score(cfg, cfg_bytes)
    else:
        search_all(cfg, cfg_bytes)


if __name__ == "__main__":
    main()
