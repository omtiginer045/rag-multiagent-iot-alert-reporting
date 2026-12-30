"""
Aşama 14 - kör puanlama formu (protokol Bölüm 14, Ek A ve Ek B)

Kullanım:
    python src/make_review_form.py --name pilot_v6 --allow-partial     # deneme formu; biten pilot raporlarıyla
    python src/make_review_form.py --name final                        # G4 onayından ve 16 koşudan sonra

Form tek bir HTML dosyasıdır, internet gerektirmez. Raporlar R01, R02 ... kodlarıyla ve rastgele sırada gösterilir; mimari adı formda yazmaz.
Bölüm 1 her mimarinin ilk tekrarını (ana karşılaştırma), Bölüm 2 diğer tekrarları içerir.
blind_key.json kodların karşılığıdır: bütün puanlar dışa aktarılıp commit edilmeden AÇILMAZ.

Çıktılar (results/14_eval/<ad>/): review_form.html (Git dışında; kaynak metni içerir), blind_key.json, form_manifest.json
"""
import argparse
import json
import os
import random
import sys
from datetime import datetime, timezone

import yaml

from agents import read_text
from preprocess import read_json, write_json
from run_agents import RAG, ROOT, load_batch, load_chunks
from split_data import git, hardware, sha256_file

RUBRIC, REFERENCE, TEMPLATE, OUT = "configs/rubric.yaml", "results/14_eval/reference_draft.md", "src/review_form.html", "results/14_eval"


def claims_of(report):
    """Puanlanacak iddialar rapordan sırayla çıkarılır; elle seçim yapılmaz."""
    out = []

    def add(unit, alert, text, evidence, sources):
        out.append({"id": f"C{len(out) + 1:02d}", "unit": unit, "alert": alert, "text": text, "evidence": evidence, "sources": sources})
    for a in report["alert_analyses"]:
        for c in a["interpretation"]:
            add("interpretation", a["alert_id"], c["statement"], c["evidence_ids"], c["source_ids"])
        k = a["risk_assessment"]
        add("risk_rationale", a["alert_id"], k["rationale"], k["evidence_ids"], k["source_ids"])
        for c in a["cve_candidates"]:
            add("cve", a["alert_id"], f"{c['cve_id']}: {c['applicability']}", [], [c["source_id"]])
    c = report["incident_correlation"]
    add("correlation", "REPORT", c["explanation"], c["evidence_ids"], [])
    return out


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description="Aşama 14 - raporlardan kör puanlama formu üretir")
    ap.add_argument("--name", required=True, help="results/13_runs altındaki klasör (final ya da pilot_...)")
    ap.add_argument("--allow-partial", action="store_true", help="Eksik koşu varken de form üretir (yalnız pilot)")
    args = ap.parse_args()
    src, out = f"{ROOT}/{args.name}", f"{OUT}/{args.name}"
    if not os.path.exists(f"{src}/plan.json"):
        sys.exit(f"[DUR] {src}/plan.json yok.")
    if os.path.exists(f"{out}/form_manifest.json"):
        sys.exit(f"[DUR] {out} zaten var. Form bir kez üretilir; yeniden üretilirse kodlar ve puanlar karışabilir.")
    plan, rubric, rag = read_json(f"{src}/plan.json"), yaml.safe_load(read_text(RUBRIC)), yaml.safe_load(read_text(RAG))
    final = plan["kind"] == "final"
    if final and args.allow_partial:
        sys.exit("[HATA] --allow-partial final formda kullanılmaz.")
    if final and (not rubric["approval"] or git("status", "--porcelain", "--", RUBRIC, REFERENCE, TEMPLATE)):
        sys.exit(f"[DUR] Final form için {RUBRIC} -> approval dolu olmalı; rubrik, referans listesi ve şablon commit edilmiş olmalı.")
    if sum(c["weight"] for c in rubric["criteria"]) != 100:
        sys.exit("[DUR] Rubrik ağırlıkları 100 etmiyor.")

    missing, unusable, usable = [], [], []
    for r in plan["runs"]:
        path = f"{src}/runs/{r['run_id']}/record.json"
        if not os.path.exists(path):
            missing.append(r["run_id"])
            continue
        rec = read_json(path)
        ok = rec["status"] == "completed" and (rec["check"] or {}).get("schema_valid")
        (usable if ok else unusable).append(r)
    if missing and not args.allow_partial:
        sys.exit("[DUR] Tamamlanmamış koşu var: " + ", ".join(missing))
    if not usable:
        sys.exit("[DUR] Puanlanabilir rapor yok.")

    # Plan kimliği eklenmezse pilot ve final formunda aynı kod sırası çıkar; pilot anahtarı finaldekini ele verir
    rng, ordered = random.Random(f"{rubric['form']['order_seed']}:{plan['plan_id']}"), []
    for part, block in ((1, [r for r in usable if r["repeat"] == 1]), (2, [r for r in usable if r["repeat"] > 1])):
        rng.shuffle(block)
        ordered += [(part, r) for r in block]
    reports, key = [], []
    for n, (part, r) in enumerate(ordered, 1):
        path = f"{src}/reports/{r['run_id']}.json"
        if sha256_file(path) != read_json(f"{src}/runs/{r['run_id']}/record.json")["report_sha256"]:
            sys.exit(f"[DUR] {path} koşu kaydındakinden farklı.")
        rep = read_json(path)
        reports.append({"code": f"R{n:02d}", "part": part, "report": rep, "claims": claims_of(rep)})
        key.append({"code": f"R{n:02d}", "part": part, **r, "report_file_sha256": sha256_file(path)})

    # Yalnız raporlarda geçen kaynak parçaları forma girer; bilinmeyen kimlik formda "bulunamadı" görünür
    chunks = load_chunks(rag["retrieval"]["selected"]["chunk_size"])
    used = {s for r in reports for c in r["claims"] for s in c["sources"]}
    used |= {s for r in reports for a in r["report"]["alert_analyses"] for x in a["recommended_actions"] for s in x["source_ids"]}
    sources = {s: {"title": chunks[s]["title"], "text": chunks[s]["text"]} for s in sorted(used & set(chunks))}
    _, batch_sha, _, batch = load_batch(plan["kind"])
    if batch_sha != plan["alerts"]["sha256"]:
        sys.exit("[DUR] Alert batch'i plandakinden farklı.")

    created = datetime.now(timezone.utc)
    form_id = created.strftime(f"review_{args.name}_%Y%m%dT%H%M%SZ")
    data = {"form_id": form_id, "final": final, "rubric": {k: rubric[k] for k in ("version", "anchors", "criteria", "claims")},
            "reference": read_text(REFERENCE) if final else None, "alerts": batch["alerts"], "sources": sources, "reports": reports}
    template = read_text(TEMPLATE)
    if template.count("/*DATA*/") != 1:
        sys.exit(f"[DUR] {TEMPLATE} içinde veri yeri bulunamadı.")
    os.makedirs(out, exist_ok=True)
    with open(f"{out}/review_form.html", "w", encoding="utf-8", newline="\n") as f:
        f.write(template.replace("/*DATA*/", json.dumps(data, ensure_ascii=False).replace("<", "\\u003c")))
    write_json({"form_id": form_id, "warning": "Bütün puanlar dışa aktarılıp commit edilmeden açılmaz.", "codes": key}, f"{out}/blind_key.json")
    write_json({"run_id": form_id, "created_at_utc": created.isoformat(timespec="seconds"), "git_commit": git("rev-parse", "HEAD"),
                "plan_id": plan["plan_id"], "kind": plan["kind"], "order_seed": rubric["form"]["order_seed"], "alerts_sha256": batch_sha,
                "config_sha256": {p: sha256_file(p) for p in (RUBRIC, REFERENCE, TEMPLATE)}, "reports": len(reports),
                "claims": sum(len(r["claims"]) for r in reports), "not_scored": [r["run_id"] for r in unusable], "missing": missing,
                "files": {f"{out}/{f}": sha256_file(f"{out}/{f}") for f in ("review_form.html", "blind_key.json")}, "hardware": hardware()},
               f"{out}/form_manifest.json")
    print(f"[OK] {out}/review_form.html: {len(reports)} rapor, {sum(len(r['claims']) for r in reports)} iddia, {len(sources)} kaynak parçası.")
    print(f"Puanlanamayan koşu: {len(unusable)} · eksik koşu: {len(missing)}")
    print("blind_key.json dosyasını puanlama bitmeden açma.")


if __name__ == "__main__":
    main()
