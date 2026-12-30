"""
Aşama 12-13 - ajan koşuları (protokol Bölüm 12 ve 13)

Kullanım (sırayla):
    python src/run_agents.py --batch pilot --name pilot_v1 --plan     # sıra, dosya hash'leri ve RAG araması; API çağrısı yok
    python src/run_agents.py --batch pilot --name pilot_v1 --only M0  # LLM'siz deneme
    python src/run_agents.py --batch pilot --name pilot_v1            # kalan koşular; yarıda kalırsa aynı komutla devam eder

Final batch (G4 onayından sonra): --batch final (ad her zaman "final", --only kullanılmaz).

Kurallar:
  - Plan bir kez yazılır. Prompt, şema, ayar ya da kod plandan sonra değişirse koşu başlamaz; pilotta yeni bir ad verilir.
  - Her koşu bağımsızdır: önceki koşunun çıktısı ya da belleği kullanılmaz (store=False).
  - Başarısız koşu tekrarlanmaz, "failed" olarak kaydedilir. Kota ya da sunucu yoğunluğu nedeniyle yarım kalan koşu baştan çalıştırılır; önceki denemenin
    çağrıları calls.jsonl'da kalır.

Çıktılar (results/13_runs/<ad>/):
    plan.json, retrieval.json, run_log.csv, reports/<run_id>.json|md, runs/<run_id>/ (record.json, calls.jsonl, messages/)
"""
import argparse
import csv
import glob
import hashlib
import json
import os
import random
import sys
import time
from datetime import datetime, timezone
from zoneinfo import ZoneInfo

import yaml

import agents
from agents import CAPACITY, CallFailed, Gemini, RunStopped, dumps, now, read_text, run_llm, run_m0, source_block
from preprocess import read_json, write_json
from report import check_report, to_markdown
from split_data import git, hardware, sha256_file

ROOT = "results/13_runs"
AGENTS, PROTOCOL, RAG, M0 = "configs/agents.yaml", "configs/protocol.yaml", "configs/rag.yaml", "configs/m0_templates.yaml"
ALERTS = {"pilot": ("results/10_alerts/pilot_alerts_batch.json", "results/10_alerts/pilot_alert_manifest.json"),
          "final": ("results/10_alerts/alerts_batch.json", "results/10_alerts/alert_manifest.json")}
LOG_FIELDS = ["run_id", "batch_id", "architecture", "repeat", "position", "status", "schema_valid", "findings", "alerts_covered", "words",
              "latency_s", "wait_s", "retrieval_ms", "calls", "attempts", "restarts", "input_tokens", "output_tokens", "thought_tokens",
              "cost_usd_paid", "cost_usd_estimated", "revised", "report_sha256", "started_at_utc", "error"]


def text_sha(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def frozen_files(cfg):
    """Plandan sonra değişmemesi gereken dosyalar ve hash'leri (satır sonundan bağımsız)."""
    prompts = sorted(f"{agents.PROMPTS}/{f}" for f in os.listdir(agents.PROMPTS) if f.endswith(".md"))
    files = [AGENTS, PROTOCOL, RAG, M0, cfg["report"]["schema"], cfg["report"]["supervisor_schema"], *prompts,
             "src/agents.py", "src/report.py", "src/retrieval.py", "src/run_agents.py"]
    return {f: text_sha(read_text(f)) for f in files}


def load_batch(kind):
    path, manifest = ALERTS[kind]
    man = read_json(manifest)
    if man["kind"] != kind or sha256_file(path) != man["files"][path]:
        sys.exit(f"[DUR] {path} manifestten farklı.")
    return path, man["files"][path], read_text(path), read_json(path)


def load_chunks(size):
    from retrieval import INDEX_MANIFEST
    info = {i["chunk_size"]: i for i in read_json(INDEX_MANIFEST)["indexes"]}[size]
    path = f"{info['folder']}/chunks.jsonl"
    if sha256_file(path) != info["chunks_sha256"]:
        sys.exit(f"[DUR] {path} manifestten farklı.")
    return {c["chunk_id"]: c for c in map(json.loads, read_text(path).split("\n")[:-1])}


# ----------------------------------------------------------------------------- plan
def make_plan(kind, name, out, cfg, protocol, rag):
    if os.path.exists(f"{out}/plan.json"):
        sys.exit(f"[DUR] {out}/plan.json zaten var; plan bir kez yazılır.")
    dirty = git("status", "--porcelain", "--untracked-files=no") != ""
    untracked = [f for f in frozen_files(cfg) if not git("ls-files", f)]
    if dirty or untracked:
        sys.exit("[DUR] Plandan önce bütün değişiklikler commit edilmeli." + "".join(f"\n  - commit edilmemiş: {f}" for f in untracked))
    if kind == "final" and not cfg["final"]["g4_approval"]:
        sys.exit("[DUR] Final koşu için G4 onayı gerekli (configs/agents.yaml -> final.g4_approval).")
    sel = rag["retrieval"]["selected"]
    if not sel or sel["k"] != protocol["agents"]["rag_top_k"]:
        sys.exit("[DUR] configs/rag.yaml -> retrieval.selected boş ya da protocol.yaml -> rag_top_k ile farklı.")
    path, sha, _, batch = load_batch(kind)

    # Sıra: her tekrar bloğu kendi içinde karıştırılır; ana karşılaştırmanın (ilk tekrar) koşuları birbirine yakın zamanda yapılır
    archs, rng = protocol["agents"]["architectures"], random.Random(cfg["runs"]["order_seed"])
    if set(archs) != set(cfg["architectures"]):
        sys.exit("[DUR] protocol.yaml ve agents.yaml mimarileri farklı.")
    repeats = protocol["agents"]["repeats"] if kind == "final" else dict.fromkeys(archs, cfg["runs"]["pilot_repeats"])
    runs = []
    for rep in range(1, max(repeats.values()) + 1):
        block = [a for a in archs if repeats[a] >= rep]
        rng.shuffle(block)
        runs += [{"run_id": f"{name}_{a}_r{rep}", "architecture": a, "repeat": rep} for a in block]

    # RAG araması bir kez yapılır; M2, M4 ve M5 aynı parçaları alır. Kaynak metni yazılmaz, yalnız kimlik ve hash
    from retrieval import Retriever, build_queries
    retriever, log = Retriever(rag, sel["chunk_size"]), []
    retriever.search(batch["alerts"][0], sel["query_mode"], sel["k"])            # ısınma; ilk sorgunun yükleme süresi ölçüme girmesin
    for a in batch["alerts"]:
        t = time.perf_counter()
        hits = retriever.search(a, sel["query_mode"], sel["k"])
        ms = (time.perf_counter() - t) * 1000
        if len(hits) != sel["k"]:
            sys.exit(f"[DUR] {a['alert_id']}: {sel['k']} parça bulunamadı.")
        log.append({"alert_id": a["alert_id"], "queries": build_queries(a, sel["query_mode"], rag["retrieval"]), "retrieval_ms": round(ms, 1),
                    "hits": [{"rank": h["rank"], "score": h["score"], "chunk_id": h["chunk"]["chunk_id"], "title": h["chunk"]["title"],
                              "text_sha256": text_sha(h["chunk"]["text"])} for h in hits]})
    os.makedirs(out, exist_ok=True)
    write_json({"selected": sel, "index_run_id": read_json("results/11_rag/index_manifest.json")["run_id"], "alerts": log}, f"{out}/retrieval.json")
    created = datetime.now(timezone.utc)
    write_json({"plan_id": created.strftime(f"agents_{name}_%Y%m%dT%H%M%SZ"), "created_at_utc": created.isoformat(timespec="seconds"),
                "kind": kind, "name": name, "git_commit": git("rev-parse", "HEAD"), "alerts": {"path": path, "sha256": sha},
                "retrieval_sha256": sha256_file(f"{out}/retrieval.json"), "order_seed": cfg["runs"]["order_seed"], "runs": runs,
                "frozen": frozen_files(cfg), "model": cfg["model"]["id"], "g4_approval": cfg["final"]["g4_approval"] if kind == "final" else None,
                "hardware": hardware()}, f"{out}/plan.json")
    n = sum(calls_max(cfg, r["architecture"]) for r in runs)
    print(f"[OK] {out}/plan.json: {len(runs)} koşu, tekrarlar hariç en çok {n} API çağrısı.")
    print("Sıra: " + " -> ".join(f"{r['architecture']}/r{r['repeat']}" for r in runs))


def calls_max(cfg, arch):
    a = cfg["architectures"][arch]
    return len(a["steps"]) + (2 if a["supervisor"] else 0)


def used_today(cfg):
    """Bu betiğin bugün (kota günü) seçili modele gönderdiği istek sayısı. AI Studio'da elle yapılan istekler burada görünmez."""
    tz = ZoneInfo(cfg["quota"]["day_timezone"])
    today, n = datetime.now(tz).date(), 0
    for path in glob.glob(f"{ROOT}/*/runs/*/calls.jsonl"):
        n += sum(r["model_requested"] == cfg["model"]["id"] and datetime.fromisoformat(r["started_at_utc"]).astimezone(tz).date() == today
                 for r in map(json.loads, filter(None, read_text(path).split("\n"))))
    return n


# ----------------------------------------------------------------------------- koşu
def price(cfg, day):
    """O gün (UTC) geçerli tarife. "from" yazmayan satır, sonraki tarifeye kadar geçerlidir."""
    return max((p for p in cfg["price_usd_per_million"]["periods"] if p.get("from", "") <= day), key=lambda p: p.get("from", ""))


def execute(run, pos, out, cfg, rag, m0, batch, batch_text, retrieval, chunks, schemas, llm):
    """Tek koşu. Sonuç ya da başarısızlık record.json'a yazılır; RunStopped'da kayıt yazılmaz."""
    arch, folder = run["architecture"], f"{out}/runs/{run['run_id']}"
    os.makedirs(f"{folder}/messages", exist_ok=True)
    os.makedirs(f"{out}/reports", exist_ok=True)
    uses_rag, session, attempts = cfg["architectures"][arch]["rag"], now(), []
    by_alert = {a["alert_id"]: [h["chunk_id"] for h in a["hits"]] for a in retrieval["alerts"]}
    retrieved = {i: {c: chunks[c]["text"] for c in ids} for i, ids in by_alert.items()} if uses_rag else {}

    log_path = f"{folder}/calls.jsonl"                   # restarts: bu koşunun daha önce yarım kalan oturum sayısı
    restarts = len({json.loads(line)["session"] for line in read_text(log_path).split("\n") if line}) if os.path.exists(log_path) else 0

    def log(rec):
        attempts.append(rec)
        with open(log_path, "a", encoding="utf-8", newline="\n") as f:
            f.write(dumps({"run_id": run["run_id"], "session": session, **rec}) + "\n")

    t, report, info, error = time.perf_counter(), None, {}, None
    try:
        if arch == "M0":
            report = run_m0(m0, rag, batch, cfg["report"]["limits"])
        else:
            report, info = run_llm(cfg, arch, llm, batch_text, source_block(by_alert, chunks), schemas, log,
                                   lambda step, obj: write_json(obj, f"{folder}/messages/{step}.json"))
    except CallFailed as e:
        error = str(e)
    wall = time.perf_counter() - t

    rec = {**run, "position": pos, "batch_id": batch["batch_id"], "started_at_utc": session, "finished_at_utc": now(),
           "status": "failed" if error else "completed", "error": error, **info}
    if report is not None:
        path = f"{out}/reports/{run['run_id']}"
        write_json(report, f"{path}.json")
        rec["check"] = check_report(report, schemas["report"], batch, retrieved, cfg["report"]["limits"])
        rec["report_sha256"] = sha256_file(f"{path}.json")
        if rec["check"]["schema_valid"]:
            with open(f"{path}.md", "w", encoding="utf-8", newline="\n") as f:
                f.write(to_markdown(report))
    p = price(cfg, session[:10])
    tokens = {k: sum(a.get(f"{k}_tokens") or 0 for a in attempts) for k in ("input", "output", "thought", "cached")}
    api_s = sum(a["latency_s"] for a in attempts if a.get("http_status") not in CAPACITY)
    ms = sum(a["retrieval_ms"] for a in retrieval["alerts"]) if uses_rag else 0
    rec.update(tokens=tokens, calls=sum(a["outcome"] == "response" for a in attempts), attempts=len(attempts), restarts=restarts,
               latency_s=round((wall if arch == "M0" else api_s) + ms / 1000, 3), wait_s=round(max(wall - api_s, 0), 1) if arch != "M0" else 0,
               retrieval_ms=round(ms, 1), cost_usd_paid=0.0 if arch != "M0" else 0,
               cost_usd_estimated=round((tokens["input"] * p["input"] + (tokens["output"] + tokens["thought"]) * p["output"]) / 1e6, 6),
               price=p, git_commit=git("rev-parse", "HEAD"), sdk_version=llm.sdk_version if llm else None,
               model_served=sorted({a["model_served"] for a in attempts if a.get("model_served")}))
    write_json(rec, f"{folder}/record.json")
    return rec


def write_log(out, plan):
    """run_log.csv, biten koşuların kayıtlarından her seferinde yeniden yazılır; başarısız koşular da listelenir."""
    with open(f"{out}/run_log.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, LOG_FIELDS, lineterminator="\n")
        w.writeheader()
        for r in plan["runs"]:
            path = f"{out}/runs/{r['run_id']}/record.json"
            if os.path.exists(path):
                rec = read_json(path)
                c = rec.get("check") or {}
                row = {**rec, **{f"{k}_tokens": rec["tokens"][k] for k in ("input", "output", "thought")}, "schema_valid": int(c.get("schema_valid", False)),
                       "findings": len(c.get("findings", [])), "alerts_covered": c.get("alerts_covered"), "words": c.get("words")}
                w.writerow({k: row.get(k) for k in LOG_FIELDS})


def run_all(kind, out, only, cfg, rag, m0):
    plan = read_json(f"{out}/plan.json")
    changed = [f for f, h in frozen_files(cfg).items() if plan["frozen"].get(f) != h]
    if changed or plan["kind"] != kind or sha256_file(f"{out}/retrieval.json") != plan["retrieval_sha256"]:
        sys.exit("[DUR] Plandan sonra değişen dosya var; pilotta yeni bir --name ile plan yap:\n  - " + "\n  - ".join(changed or ["plan ya da retrieval.json"]))
    path, sha, batch_text, batch = load_batch(kind)
    if sha != plan["alerts"]["sha256"]:
        sys.exit("[DUR] Alert batch'i plandakinden farklı.")
    retrieval, chunks = read_json(f"{out}/retrieval.json"), load_chunks(rag["retrieval"]["selected"]["chunk_size"])
    for h in (h for a in retrieval["alerts"] for h in a["hits"]):
        if text_sha(chunks[h["chunk_id"]]["text"]) != h["text_sha256"]:
            sys.exit(f"[DUR] {h['chunk_id']} metni arama kaydından farklı.")
    schemas = {"report": read_json(cfg["report"]["schema"]), "supervision": read_json(cfg["report"]["supervisor_schema"])}
    todo = [(n, r) for n, r in enumerate(plan["runs"], 1) if (not only or r["architecture"] in only)
            and not os.path.exists(f"{out}/runs/{r['run_id']}/record.json")]
    llm = Gemini(cfg) if any(r["architecture"] != "M0" for _, r in todo) else None
    print(f"{out}: {len(todo)} koşu yapılacak. Alert batch SHA-256: {sha[:16]}…")
    for n, r in todo:
        need, used, limit = calls_max(cfg, r["architecture"]), used_today(cfg), cfg["quota"]["requests_per_day"]
        if need and used + need > limit:                 # koşu ortada kalmasın diye başlamadan durur
            write_log(out, plan)
            sys.exit(f"[DURDU] Günlük kota yetmiyor: bugün {used}/{limit} istek kullanıldı, {r['run_id']} en çok {need} istek ister. "
                     "Kota sıfırlanınca aynı komutla devam et.")
        print(f"[{n}/{len(plan['runs'])}] {r['run_id']} başladı")
        try:
            rec = execute(r, n, out, cfg, rag, m0, batch, batch_text, retrieval, chunks, schemas, llm)
        except RunStopped as e:
            write_log(out, plan)
            sys.exit(f"[DURDU] {e}\n{r['run_id']} tamamlanmadı; sorun giderilince aynı komutla baştan çalışır. Biten koşular kayıtlı.")
        c = rec.get("check") or {}
        print(f"      {rec['status']} · {rec['latency_s']:.1f} sn · {rec['calls']} çağrı · {sum(rec['tokens'][k] for k in ('input', 'output', 'thought'))} token · "
              f"şema {'geçerli' if c.get('schema_valid') else 'GEÇERSİZ'} · bulgu {len(c.get('findings', []))}" + (f" · {rec['error']}" if rec["error"] else ""))
        write_log(out, plan)
    left = [r["run_id"] for r in plan["runs"] if not os.path.exists(f"{out}/runs/{r['run_id']}/record.json")]
    print(f"[OK] {out}/run_log.csv yazıldı. Kalan koşu: {len(left)}")


def main():
    sys.stdout.reconfigure(encoding="utf-8", line_buffering=True)
    ap = argparse.ArgumentParser(description="Aşama 12-13 - ajan mimarilerini (M0-M5) aynı alert batch'iyle çalıştırır")
    ap.add_argument("--batch", required=True, choices=["pilot", "final"])
    ap.add_argument("--name", help="Çıktı klasörünün adı (pilotta zorunlu, örn. pilot_v1)")
    ap.add_argument("--plan", action="store_true", help="Sırayı ve hash'leri yazar, RAG aramasını yapar; API çağrısı yoktur.")
    ap.add_argument("--only", nargs="+", metavar="M", help="Yalnız bu mimariler (yalnız pilotta)")
    args = ap.parse_args()
    if args.batch == "final":
        if args.name or args.only:
            sys.exit("[HATA] Final koşuda --name ve --only kullanılmaz.")
        args.name = "final"
    elif not args.name or not args.name.startswith("pilot"):
        sys.exit("[HATA] Pilotta 'pilot' ile başlayan bir --name gerekli.")
    cfg, protocol, rag, m0 = (yaml.safe_load(read_text(p)) for p in (AGENTS, PROTOCOL, RAG, M0))
    unknown = set(args.only or []) - set(cfg["architectures"])
    if unknown:
        sys.exit(f"[HATA] Bilinmeyen mimari: {', '.join(sorted(unknown))}")
    out = f"{ROOT}/{args.name}"
    if args.plan:
        make_plan(args.batch, args.name, out, cfg, protocol, rag)
    elif not os.path.exists(f"{out}/plan.json"):
        sys.exit(f"[DUR] {out}/plan.json yok. Önce --plan ile çalıştır.")
    else:
        run_all(args.batch, out, args.only, cfg, rag, m0)


if __name__ == "__main__":
    main()
