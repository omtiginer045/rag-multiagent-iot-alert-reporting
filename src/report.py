"""
Aşama 12 - ortak rapor: şema, denetim, Markdown (protokol Bölüm 13 ve Ek A)

Bütün mimarilerin raporu aynı şemayla denetlenir ve aynı şablonla Markdown'a çevrilir. Buradaki denetim yalnız makineyle
doğrulanabilen noktalara bakar (alan, kimlik, sayı, uzunluk); iddiaların doğruluğunu insan değerlendirici puanlar.
"""
import re

from jsonschema import Draft202012Validator

LEVELS = {"high": "Yüksek", "medium": "Orta", "low": "Düşük", "undetermined": "Belirlenemedi"}
CORRELATION = {"supported": "Kanıt var", "not_supported": "Kanıt yok", "unknown": "Bilinmiyor"}
CVE = re.compile(r"CVE-\d{4}-\d{4,}")
TURKISH = re.compile("[çğıöşüÇĞİÖŞÜ]")


LIMITS = ("minItems", "maxItems", "minimum", "maximum")


def api_schema(schema):
    """
    API'ye giden kopya: açıklayıcı üst alanlar ve sayı/uzunluk sınırları çıkarılır; Gemini iç içe sınırları "too many states" diye reddediyor.
    Alanlar, türler ve sabit seçenekler aynı kalır. Sınırlar prompt'ta yazar ve yanıt geldikten sonra asıl şemayla denetlenir.
    """
    def strip(obj):
        if isinstance(obj, dict):
            return {k: strip(v) for k, v in obj.items() if k not in LIMITS}
        return [strip(v) for v in obj] if isinstance(obj, list) else obj
    return strip({k: v for k, v in schema.items() if k not in ("$schema", "title", "description")})


def stage_schema(schema, fields):
    """Ara ajan çıktısının şeması: rapor şemasının yalnız istenen alanları."""
    items = schema["properties"]["alert_analyses"]["items"]
    alert = {**items, "required": fields["alert"], "properties": {k: items["properties"][k] for k in fields["alert"]}}
    props = {"alert_analyses": {**schema["properties"]["alert_analyses"], "items": alert},
             **{k: schema["properties"][k] for k in fields["top"]}}
    return {"type": "object", "additionalProperties": False, "required": list(props), "properties": props}


def schema_errors(obj, schema):
    return [f"{'/'.join(map(str, e.absolute_path)) or '(kök)'}: {e.message[:200]}"
            for e in sorted(Draft202012Validator(schema).iter_errors(obj), key=lambda e: list(map(str, e.absolute_path)))]


def strings(obj):
    if isinstance(obj, str):
        yield obj
    elif isinstance(obj, (dict, list)):
        for v in obj.values() if isinstance(obj, dict) else obj:
            yield from strings(v)


def words(obj):
    """Açıklama metinlerindeki kelimeler; kimlik ve sınıf adları sayılmaz."""
    skip = {"alert_id", "batch_id", "evidence_id", "evidence_ids", "source_id", "source_ids", "citations", "cve_id", "predicted_class",
            "level", "status", "references"}
    if isinstance(obj, str):
        return len(obj.split())
    if isinstance(obj, dict):
        return sum(words(v) for k, v in obj.items() if k not in skip)
    return sum(map(words, obj)) if isinstance(obj, list) else 0


def ascii_texts(obj):
    """En az 60 harfli olup hiç Türkçe harf içermeyen metin sayısı ("olculmustur" gibi yazım). Kaynak başlıkları verilmez."""
    return sum(sum(c.isalpha() for c in s) >= 60 and not TURKISH.search(s) for s in strings(obj))


def check_report(report, schema, batch, retrieved, limits):
    """
    retrieved: {alert_id: {source_id: metin}}; RAG kullanmayan mimaride boş.
    Döner: {"schema_valid", "schema_errors", "findings": [{type, alert_id, detail}], "words", "alerts_covered"}
    """
    errors = schema_errors(report, schema)
    out = {"schema_valid": not errors, "schema_errors": errors, "findings": [], "words": words(report), "alerts_covered": None}
    if errors:
        return out                                  # yapı bozuksa kimlik denetimi güvenilir değildir
    note = lambda kind, alert, detail: out["findings"].append({"type": kind, "alert_id": alert, "detail": str(detail)})
    alerts = {a["alert_id"]: a for a in batch["alerts"]}
    ids = [a["alert_id"] for a in report["alert_analyses"]]
    out["alerts_covered"] = len(set(ids) & set(alerts))
    if report["batch_id"] != batch["batch_id"]:
        note("wrong_batch_id", "REPORT", report["batch_id"])
    for i in sorted(set(ids) | set(alerts)):
        if ids.count(i) != 1 or i not in alerts:
            note("alert_coverage", i, f"raporda {ids.count(i)} kez")
    ranks, ranked = ([r[k] for r in report["risk_priorities"]] for k in ("rank", "alert_id"))
    if sorted(ranks) != list(range(1, len(alerts) + 1)) or sorted(ranked) != sorted(alerts):
        note("risk_priorities", "REPORT", "her kayıt ve her sıra bir kez kullanılmamış")

    used_sources, all_sources = set(), {c for d in retrieved.values() for c in d}
    for a in report["alert_analyses"]:
        i = a["alert_id"]
        if i not in alerts:
            continue
        evidence, sources, src = {e["evidence_id"] for e in alerts[i]["evidence"]}, retrieved.get(i, {}), alerts[i]
        pred = a["detector_prediction"]
        if pred["predicted_class"] != src["predicted_class"]:
            note("prediction_changed", i, pred["predicted_class"])
        elif abs(pred["probability"] - src["probabilities"][src["predicted_class"]]) > 0.01:
            note("probability_changed", i, pred["probability"])
        groups = a["interpretation"] + [a["risk_assessment"]]
        ev = [e["evidence_id"] for e in a["observed_evidence"]] + [x for g in groups for x in g["evidence_ids"]]
        so = [x for g in groups + a["recommended_actions"] for x in g["source_ids"]] + [c["source_id"] for c in a["cve_candidates"]]
        for x in sorted(set(ev) - evidence):
            note("unknown_evidence_id", i, x)
        for x in sorted(set(so) - set(sources)):
            note("source_from_other_alert" if x in all_sources else "unknown_source_id", i, x)
        for x in sorted(set(ev + so) ^ set(a["citations"])):
            note("citations_mismatch", i, x)
        used_sources |= set(so)
        allowed = {c for t in sources.values() for c in CVE.findall(t)}
        for c in sorted({c for t in strings(a) for c in CVE.findall(t)} - allowed):
            note("cve_not_retrieved", i, c)
        for field, key in (("observed_evidence", "evidence_per_alert"), ("interpretation", "claims_per_alert"),
                           ("recommended_actions", "actions_per_alert")):
            if len(a[field]) > limits[key]:
                note("over_limit", i, f"{field}: {len(a[field])} > {limits[key]}")
    all_ids = {e["evidence_id"] for a in alerts.values() for e in a["evidence"]}
    for x in sorted(set(report["incident_correlation"]["evidence_ids"]) - all_ids):
        note("unknown_evidence_id", "REPORT", x)
    for x in sorted({r["source_id"] for r in report["references"]} ^ used_sources):
        note("references_mismatch", "REPORT", x)
    all_cves = {c for d in retrieved.values() for t in d.values() for c in CVE.findall(t)}
    general = {k: v for k, v in report.items() if k != "alert_analyses"}
    n = ascii_texts({k: v for k, v in report.items() if k != "references"})
    if n:
        note("no_turkish_letters", "REPORT", f"{n} metin")
    for c in sorted({c for t in strings(general) for c in CVE.findall(t)} - all_cves):
        note("cve_not_retrieved", "REPORT", c)
    for name, value, limit in (("executive_summary", words(report["executive_summary"]), limits["summary_words"]),
                               ("limitations", len(report["limitations"]), limits["limitations"]),
                               ("total_words", out["words"], limits["total_words"])):
        if value > limit:
            note("over_limit", "REPORT", f"{name}: {value} > {limit}")
    return out


def to_markdown(r):
    """Şemaya uyan raporu Ek A'daki bölüm sırasıyla yazar. Mimari adı yazılmaz (kör değerlendirme)."""
    ids = lambda *groups: (" [" + ", ".join(x for g in groups for x in g) + "]") if any(groups) else ""
    cell = lambda s: str(s).replace("|", "\\|").replace("\n", " ")
    alerts, rank = r["alert_analyses"], {p["alert_id"]: p for p in r["risk_priorities"]}
    out = [f"# Olay raporu: {r['batch_id']}", "", "## 1. Yönetici özeti", "", r["executive_summary"], "", "## 2. Kayıtlar", "",
           "| Kayıt | IDS tahmini | Olasılık | Risk |", "|---|---|---|---|"]
    out += [f"| {a['alert_id']} | {a['detector_prediction']['predicted_class']} | {a['detector_prediction']['probability']:.3f} "
            f"| {LEVELS[a['risk_assessment']['level']]} |" for a in alerts]
    out += ["", "## 3. Saldırı analizi", ""]
    for a in alerts:
        out += [f"### {a['alert_id']}", "", *(f"- {c['statement']}{ids(c['evidence_ids'], c['source_ids'])}" for c in a["interpretation"]), ""]
    out += ["## 4. Kanıtlar", ""]
    for a in alerts:
        out += [f"### {a['alert_id']}", "", *(f"- {e['observation']} [{e['evidence_id']}]" for e in a["observed_evidence"]), ""]
    out += ["## 5. Tehdit bilgisi", ""]
    cves = [f"- {a['alert_id']}: {c['cve_id']}. {c['applicability']} [{c['source_id']}]" for a in alerts for c in a["cve_candidates"]]
    out += cves or ["CVE adayı yok."]
    out += ["", "## 6. Risk değerlendirmesi", "", "| Sıra | Kayıt | Risk | Gerekçe | Öncelik nedeni |", "|---|---|---|---|---|"]
    for a in sorted(alerts, key=lambda a: rank[a["alert_id"]]["rank"] if a["alert_id"] in rank else 99):
        k, p = a["risk_assessment"], rank.get(a["alert_id"], {"rank": "?", "reason": ""})
        out.append(f"| {p['rank']} | {a['alert_id']} | {LEVELS[k['level']]} | {cell(k['rationale'] + ids(k['evidence_ids'], k['source_ids']))} "
                   f"| {cell(p['reason'])} |")
    c = r["incident_correlation"]
    out += ["", "## 7. Kayıtlar arası ilişki", "", f"**{CORRELATION[c['status']]}.** {c['explanation']}{ids(c['evidence_ids'])}", "", "## 8. Öneriler", ""]
    for a in alerts:
        out += [f"### {a['alert_id']}", "", *(f"- {x['action']} *Koşul:* {x['condition']}{ids(x['source_ids'])}" for x in a["recommended_actions"]), ""]
    out += ["## 9. Sınırlar ve belirsizlik", "", *(f"- {x}" for x in r["limitations"]), "", *(f"- **{a['alert_id']}:** {a['uncertainty']}" for a in alerts)]
    out += ["", "## 10. Kaynaklar", "", *([f"- [{x['source_id']}] {x['title']}" for x in r["references"]] or ["Dış kaynak kullanılmadı."]), ""]
    return "\n".join(out)
