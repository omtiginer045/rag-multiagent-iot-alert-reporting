"""
Aşama 12 - ajan mimarileri M0-M5 (protokol Bölüm 12)

M0 kural tabanlı · M1 tek LLM · M2 M1 + RAG · M3 Analyst -> Remediator -> Reporter · M4 M3 + RAG · M5 M4 + Supervisor (en çok 1 revizyon)
Ayarlar configs/agents.yaml, görev metinleri prompts/. Ajanların aracı yoktur: yalnız metin alır, JSON döndürür; ağda işlem yapamaz.
Çalıştırma: src/run_agents.py
"""
import json
import os
import sys
import time
from datetime import datetime, timezone
from string import Template

from report import api_schema, schema_errors, stage_schema

PROMPTS = "prompts"
SOURCE_FIELDS = ("title", "section", "text")
REMINDER = "Yukarıdaki kurallara göre yalnız JSON döndür. Açıklamaları doğru Türkçe yazımla, ç, ğ, ı, İ, ö, ş ve ü harflerini kullanarak yaz."
CAPACITY = {429: "kota sınırı", 503: "model aşırı yoğun"}      # hizmet kapasitesi: model sonuç üretmedi, koşu başarısız sayılmaz


class CallFailed(Exception):
    """Çağrı sonuç vermedi; koşu başarısız sayılır ve raporlanır."""


class RunStopped(Exception):
    """Kota, yoğunluk ya da ayar sorunu; model sonuç üretmedi. Koşu başarısız sayılmaz, daha sonra baştan çalıştırılır."""


def read_text(path):
    with open(path, encoding="utf-8") as f:          # satır sonları normalleşir; hash Windows'ta değişmez
        return f.read()


def dumps(obj):
    return json.dumps(obj, ensure_ascii=False, separators=(",", ":"))


def now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


# ----------------------------------------------------------------------------- prompt
def system_prompt(cfg, role, revision=False):
    names = ["common"] + [f"task_{t}" for t in cfg["roles"][role]["tasks"]] + (["revision"] if revision else [])
    return "\n\n".join(Template(read_text(f"{PROMPTS}/{n}.md").strip()).substitute(cfg["report"]["limits"]) for n in names)


def user_input(batch_text, sources=None, **blocks):
    """Girdi blokları. Alert batch'i dosyadaki metniyle, değiştirilmeden gönderilir. Son satır bütün ajanlarda aynıdır."""
    parts = [f"ALERT_BATCH:\n{batch_text.strip()}"]
    if sources is not None:
        parts.append(f"SOURCES:\n{dumps(sources)}")
    return "\n\n".join(parts + [f"{name}:\n{dumps(value)}" for name, value in blocks.items()] + [REMINDER])


def source_block(retrieval, chunks):
    """retrieval: {alert_id: [chunk_id]}. Birden çok kayda gelen parça bir kez yazılır; for_alerts hangi kayıtlarda kullanılabileceğini gösterir."""
    order = list(dict.fromkeys(c for ids in retrieval.values() for c in ids))
    return {"by_alert": retrieval, "documents": [{"source_id": c, "for_alerts": [i for i, ids in retrieval.items() if c in ids],
                                                      **{k: chunks[c][k] for k in SOURCE_FIELDS}} for c in order]}


# ----------------------------------------------------------------------------- Gemini
def load_key(name):
    """Anahtar önce ortam değişkeninden, yoksa .env dosyasından okunur. Hiçbir yere yazılmaz."""
    key = os.environ.get(name, "").strip()
    if not key and os.path.exists(".env"):
        for line in read_text(".env").lstrip("\ufeff").splitlines():
            k, _, v = line.partition("=")
            if k.strip() == name:
                key = v.strip().strip("\"'")
    if not key:
        sys.exit(f"[DUR] {name} bulunamadı. Proje klasöründeki .env dosyasına {name}=... satırını ekle.")
    return key


class Gemini:
    """Tek yönlü, birbirinden bağımsız çağrılar. SDK'nın gizli tekrarları kapalıdır; her deneme calls.jsonl'a yazılır."""

    def __init__(self, cfg):
        from google import genai
        from google.genai import types
        self.model, self.calls, self.quota = cfg["model"], cfg["calls"], cfg["quota"]
        for k in ("requests_per_minute", "requests_per_day"):
            if not self.quota[k]:
                sys.exit(f"[DUR] configs/agents.yaml -> quota.{k} boş. AI Studio'daki sınırı yaz.")
        self.key, self.last = load_key(self.model["api_key_env"]), 0.0
        self.sdk_version = genai.__version__
        self.client = genai.Client(api_key=self.key, http_options=types.HttpOptions(
            timeout=self.calls["timeout_s"] * 1000, retry_options=types.HttpRetryOptions(attempts=1)))

    def _once(self, system, text, schema):
        gap = 60 / self.quota["requests_per_minute"] - (time.monotonic() - self.last)
        if gap > 0:
            time.sleep(gap)
        self.last = time.monotonic()
        return self.client.interactions.create(
            model=self.model["id"], system_instruction=system, input=text, store=False, automatic_continuation=False,
            response_format={"type": "text", "mime_type": "application/json", "schema": api_schema(schema)},
            generation_config={"max_output_tokens": self.model["max_output_tokens"], "thinking_level": self.model["thinking_level"]})

    def call(self, step, system, text, schema, log):
        """log: her denemenin kaydını yazan fonksiyon. Döner: ayrıştırılmış JSON."""
        technical, waits, attempt = 0, 0, 0
        while True:
            attempt += 1
            rec = {"step": step, "attempt": attempt, "started_at_utc": now(), "model_requested": self.model["id"]}
            t = time.perf_counter()
            try:
                r = self._once(system, text, schema)
            except Exception as e:
                if not hasattr(e, "status_code"):
                    raise                                # API hatası değil: kod hatası gizlenmez
                code = e.status_code
                rec.update(outcome="api_error", http_status=code, error_type=type(e).__name__,
                           error=str(e).replace(self.key, "***")[:1000], latency_s=round(time.perf_counter() - t, 3))
                log(rec)
                if code in CAPACITY:
                    if waits == len(self.calls["capacity_waits_s"]):
                        raise RunStopped(f"{step}: {CAPACITY[code]} (HTTP {code}), beklemeler bitti.") from e
                    print(f"      {CAPACITY[code]} (HTTP {code}); {self.calls['capacity_waits_s'][waits]} sn bekleniyor")
                    time.sleep(self.calls["capacity_waits_s"][waits])
                    waits += 1
                    continue
                if code is not None and 400 <= code < 500 and code != 408:
                    raise RunStopped(f"İstek reddedildi (HTTP {code}): {rec['error'][:300]}") from e
                reason = f"{type(e).__name__} (HTTP {code})"
            else:
                u, out = r.usage, r.output_text or ""
                rec.update(outcome="response", api_status=str(r.status), model_served=str(r.model) if r.model else None,
                           latency_s=round(time.perf_counter() - t, 3), output_text=out,
                           **{f"{k}_tokens": getattr(u, f"total_{k}_tokens", None) for k in ("input", "output", "thought", "cached")})
                log(rec)
                if r.status == "completed" and out:
                    try:
                        obj = json.loads(out)
                    except json.JSONDecodeError as e:
                        raise CallFailed(f"{step}: geçersiz JSON ({e})") from e      # model sonucu; tekrar denenmez
                    if not isinstance(obj, dict):
                        raise CallFailed(f"{step}: JSON bir nesne değil")
                    return obj
                if r.status != "failed":
                    raise CallFailed(f"{step}: yanıt tamamlanmadı (durum: {r.status})")
                reason = "API durumu: failed"
            if technical == self.calls["technical_retries"]:
                raise CallFailed(f"{step}: {reason}, teknik tekrar hakkı bitti")
            technical += 1
            print(f"      {reason}; teknik tekrar {technical}")
            time.sleep(self.calls["technical_retry_wait_s"])


# ----------------------------------------------------------------------------- mimariler
def run_llm(cfg, arch, llm, batch_text, sources, schemas, log, save):
    """
    M1-M5. schemas: {"report", "supervision"}; save(ad, çıktı) ara mesajları saklar.
    Döner: rapor, {"stage_schema_errors", "revised", "issues"}
    """
    a, info = cfg["architectures"][arch], {"stage_schema_errors": {}, "revised": None, "issues": None}
    sources = sources if a["rag"] else None
    kinds = {"report": schemas["report"], "supervision": schemas["supervision"],
             **{k: stage_schema(schemas["report"], f) for k, f in cfg["stage_fields"].items()}}
    names = {"analysis": "ANALYSIS", "remediation": "REMEDIATION"}

    def ask(step, role, blocks, revision=False):
        schema = kinds[cfg["roles"][role]["output"]]
        out = llm.call(step, system_prompt(cfg, role, revision), user_input(batch_text, sources, **blocks), schema, log)
        save(step, out)
        errors = schema_errors(out, schema)
        if errors:
            info["stage_schema_errors"][step] = errors
        return out

    blocks, out = {}, None
    for role in a["steps"]:
        out = ask(role, role, blocks)
        kind = cfg["roles"][role]["output"]
        if kind != "report":
            blocks = {**blocks, names[kind]: out}        # sonraki ajan orijinal kanıtı ve bütün önceki çıktıları görür
    if a["supervisor"]:
        review = ask("supervisor", "supervisor", {"REPORT": out})
        issues = review.get("issues", [])
        info.update(issues=len(issues), revised=bool(review.get("needs_revision") and issues))
        if info["revised"]:
            out = ask("reporter_revision", "reporter", {**blocks, "REPORT": out, "REVIEW": review}, revision=True)
    return out, info


def run_m0(tpl, rag_cfg, batch, limits):
    """Kural tabanlı rapor: sabit metinler ve alert'teki sayılar. Aynı girdi her zaman aynı raporu verir."""
    fmt = lambda v: (f"{v:.0f}" if abs(v) >= 1000 else f"{v:.4g}") if isinstance(v, float) else str(v)
    rt, order = rag_cfg["retrieval"], {"high": 0, "medium": 1, "low": 2}
    analyses = []
    for a in batch["alerts"]:
        cls, t = a["predicted_class"], tpl["classes"][a["predicted_class"]]
        p, by_feature = a["probabilities"][cls], {e["feature"]: e for e in a["evidence"]}
        seen = [f for f in [*rt["protocol_features"], *rt["flag_features"]]
                if by_feature[f]["value"] is not None and by_feature[f]["value"] >= rt["observed_threshold"]]
        shown = [by_feature[f] for f in [*tpl["evidence_features"], *seen]][:limits["evidence_per_alert"]]
        seen_ids = [by_feature[f]["evidence_id"] for f in seen]
        second = max((c for c in a["probabilities"] if c != cls), key=a["probabilities"].get)
        claims = [{"statement": f"IDS bu kaydı {cls} olarak sınıflandırdı (olasılık {p:.3f}); bu, doğrulanmamış bir tahmindir.",
                   "evidence_ids": [], "source_ids": []},
                  {"statement": t["meaning"], "evidence_ids": [], "source_ids": []}]
        if seen:
            claims.append({"statement": f"Değeri en az {rt['observed_threshold']} olan protokol ve bayrak özellikleri: {', '.join(seen)}.",
                           "evidence_ids": seen_ids, "source_ids": []})
        analyses.append({
            "alert_id": a["alert_id"], "detector_prediction": {"predicted_class": cls, "probability": p},
            "observed_evidence": [{"evidence_id": e["evidence_id"], "observation": f"{e['feature']} = "
                                   f"{fmt(e['value']) if e['value'] is not None else 'eksik'}"} for e in shown],
            "interpretation": claims,
            "uncertainty": f"İkinci en yüksek olasılık {second} sınıfında ({a['probabilities'][second]:.3f}). Cihaz, adres ve zaman bilgisi olmadan "
                           "tahmin doğrulanamaz.",
            "risk_assessment": {"level": t["risk"], "rationale": tpl["risk_rationale"], "evidence_ids": [], "source_ids": []},
            "recommended_actions": [{**x, "source_ids": []} for x in t["actions"]],
            "cve_candidates": [],
            "citations": list(dict.fromkeys([e["evidence_id"] for e in shown] + (seen_ids if seen else []))),
        })
    ranked = sorted(analyses, key=lambda x: (order[x["risk_assessment"]["level"]], -x["detector_prediction"]["probability"], x["alert_id"]))
    counts = {}
    for x in analyses:
        c = x["detector_prediction"]["predicted_class"]
        counts[c] = counts.get(c, 0) + 1
    return {
        "batch_id": batch["batch_id"],
        "executive_summary": f"IDS {len(analyses)} kayıt için şu tahminleri verdi: {', '.join(f'{c} ({n})' for c, n in counts.items())}. Tahminler "
                             f"doğrulanmamıştır. İnceleme {ranked[0]['alert_id']} kaydından başlamalıdır. Cihaz, adres ve zaman bilgisi yoktur.",
        "alert_analyses": analyses,
        "risk_priorities": [{"rank": n, "alert_id": x["alert_id"], "reason": "Sınıfa bağlı risk seviyesi, ardından tahmin olasılığı."}
                            for n, x in enumerate(ranked, 1)],
        "incident_correlation": {"status": "unknown", "explanation": tpl["correlation"], "evidence_ids": []},
        "limitations": tpl["limitations"], "references": [],
    }
