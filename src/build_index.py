"""
Aşama 11 - RAG indeksinin kurulması (protokol Bölüm 11)

Dondurulmuş kaynaklar (src/fetch_sources.py) temizlenir, parçalara (chunk) bölünür, embedding'leri hesaplanır ve FAISS
indeksine yazılır. Parça boyutu adaylarının her biri için ayrı indeks kurulur; seçim validation pilotunda yapılır.

  - Her CVE tek kayıttır: CISA KEV kaydı ile aynı CVE'nin NVD kaydı (açıklama, CVSS, CWE, sürüm aralığı) birleştirilir.
  - ATT&CK: her teknik için açıklama ve o tekniğe bağlı savunmalar (mitigation). Kaldırılmış nesneler alınmaz.
  - Belgeler: başlık yapısı korunur; kaynakça bölümü, sayfa üst/alt bilgisi ve içindekiler satırları çıkarılır.
  - Talimat gibi görünen parçalar (configs/rag.yaml -> injection_patterns) indekse girmez, listelenir.

Kullanım:
    python src/build_index.py            # indeksleri kurar
    python src/build_index.py --check    # yeniden kurar, hiçbir dosyayı değiştirmeden öncekiyle karşılaştırır

Çıktılar:
    knowledge/index_<boyut>/chunks.jsonl, index.faiss    Git dışında
    results/11_rag/index_manifest.json, index_report.md, excluded_chunks.csv
"""
import argparse
import csv
import hashlib
import html
import importlib.util
import json
import os
import re
import sys
import time
import unicodedata
from collections import Counter, defaultdict
from datetime import datetime, timezone
from html.parser import HTMLParser

import numpy as np
import yaml

from preprocess import read_json, write_json
from split_data import git, hardware, sha256_file

OUT_DIR = "results/11_rag"
SNAPSHOT = f"{OUT_DIR}/snapshot_manifest.json"
MANIFEST = f"{OUT_DIR}/index_manifest.json"
VOID = {"br", "img", "hr", "input", "meta", "link", "source", "wbr", "area", "base", "col", "embed", "track"}
BLOCK = {"p", "div", "li", "ul", "ol", "tr", "table", "section", "br", "h1", "h2", "h3", "h4", "h5", "h6", "pre"}


# ---------------- Metin temizleme ----------------
def normalize(text):
    """Görünmez/kontrol karakterlerini atar, boşlukları sadeleştirir. Boş satır paragraf ayracı olarak kalır."""
    text = unicodedata.normalize("NFKC", text)
    text = "".join(c for c in text if c in "\n\t" or unicodedata.category(c) not in ("Cc", "Cf", "Co", "Cn"))
    text = re.sub(r"[ \t]+", " ", text)
    return re.sub(r"\n\s*\n+", "\n\n", re.sub(r" ?\n ?", "\n", text)).strip()


def strip_markup(text):
    """ATT&CK ve NVD metinleri: kaynak işaretleri, markdown bağlantıları ve HTML etiketleri."""
    text = re.sub(r"\(Citation: [^)]*\)", "", html.unescape(text))
    text = re.sub(r"\[([^\]]+)\]\((?:https?:|/)[^)]*\)", r"\1", text)
    return normalize(re.sub(r"</?(?:code|br|p|i|b|li|ul)\s*/?>", " ", text))


class SectionText(HTMLParser):
    """Belirli bir CSS sınıfını taşıyan bölümlerin metnini alır."""

    def __init__(self, css_class):
        super().__init__(convert_charrefs=True)
        self.css_class, self.depth, self.skip, self.parts = css_class, 0, 0, []

    def handle_starttag(self, tag, attrs):
        if tag in VOID:
            if self.depth and tag == "br":
                self.parts.append("\n")
            return
        if self.depth or self.css_class in (dict(attrs).get("class") or "").split():
            self.depth += 1
        if self.depth:
            self.skip += tag in ("script", "style")
            if tag in BLOCK:
                self.parts.append("\n\n## " if tag in ("h2", "h3", "h4") else "\n\n")

    def handle_endtag(self, tag):
        if tag in VOID or not self.depth:
            return
        self.skip -= tag in ("script", "style")
        if tag in BLOCK:
            self.parts.append("\n\n")
        self.depth -= 1

    def handle_data(self, data):
        if self.depth and not self.skip:
            self.parts.append(re.sub(r"\s+", " ", data))


# ---------------- Kaynak okuyucular: (doc_id, başlık, bölüm, metin, meta) ----------------
def split_sections(text, heading):
    """Metni başlık satırlarından böler. Döner: (bölüm adı, metin)."""
    name, lines, out = "", [], []
    for line in text.split("\n"):
        m = heading.match(line)
        if m:
            out.append((name, "\n".join(lines)))
            name, lines = m.group(1).strip(" #*"), []
        else:
            lines.append(line)
    out.append((name, "\n".join(lines)))
    return [(n, t) for n, t in out if t.strip()]


def cut_references(text, pattern, sid):
    """Kaynakça ve sonrasını atar. Son eşleşme alınır; belgenin ilk yarısındaysa içindekiler satırı sayılır ve durulur."""
    found = list(pattern.finditer(text))
    if not found or found[-1].start() < len(text) * 0.4:
        sys.exit(f"[DUR] {sid}: kaynakça başlığı beklenen yerde bulunamadı.")
    first = next(m for m in found if m.start() >= len(text) * 0.4)
    return text[:first.start()]


def read_rfc(path, src):
    text = open(path, encoding="utf-8").read().replace("\r\n", "\n")
    # Sayfa altı ("... [Page n]") ve sayfa üstü ("RFC n   başlık   tarih")
    lines = [ln for ln in text.replace("\f", "\n").split("\n")
             if not re.search(r"\[Page \d+\]\s*$", ln) and not re.match(r"^RFC \d+\s{2,}.*\d{4}\s*$", ln)
             and not re.search(r"(\. ?){4,}\s*\d+\s*$", ln)]
    text = re.sub(r"\n{3,}", "\n\n", "\n".join(lines))
    text = cut_references(text, re.compile(r"^\d+\.\s+(?:Normative |Informative )?References\s*$", re.M), src["source_id"])
    for name, body in split_sections(text, re.compile(r"^(\d+(?:\.\d+)*\.?\s+[A-Z].{2,90})$")):
        yield src["source_id"], src["title"], name, normalize(body), {}


def read_markdown(path, src):
    text = open(path, encoding="utf-8").read().replace("\r\n", "\n")
    text = cut_references(text, re.compile(r"^#+ *(?:References|Related Articles).*$", re.M), src["source_id"])
    text = re.sub(r"!\[[^\]]*\]\([^)]*\)|<!--.*?-->", "", text, flags=re.S)
    text = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", text)
    for name, body in split_sections(text, re.compile(r"^(#{1,6} .+)$")):
        yield src["source_id"], src["title"], name, normalize(body), {}


def read_html(path, src, css_class):
    parser = SectionText(css_class)
    parser.feed(open(path, encoding="utf-8").read())
    text = normalize("".join(parser.parts))
    if len(text) < 2000:
        sys.exit(f"[DUR] {src['source_id']}: sayfa metni bulunamadı ({len(text)} karakter).")
    for name, body in split_sections(text, re.compile(r"^(## .+)$")):
        yield src["source_id"], src["title"], name, body, {}


def read_pdf(path, src):
    from pypdf import PdfReader
    pages = [[ln.strip() for ln in (p.extract_text() or "").split("\n")] for p in PdfReader(path).pages]
    # Sayfaların üçte birinden fazlasında geçen satır (sayı farkı gözetmeden) üst/alt bilgidir
    key = lambda ln: re.sub(r"\d+", "#", ln)
    seen = Counter(k for page in pages for k in {key(ln) for ln in page if ln})
    limit = max(3, len(pages) / 3)
    for n, page in enumerate(pages, 1):
        keep = [ln for ln in page if ln and seen[key(ln)] < limit and not re.search(r"(\. ?){4,}\s*\w+$", ln)]
        text = re.sub(r"(\w)-\n([a-z])", r"\1\2", "\n".join(keep))
        if text.strip():
            yield src["source_id"], src["title"], f"page {n}", normalize(text), {"page": n}


def read_attack(path, src):
    objects = [o for o in json.load(open(path, encoding="utf-8"))["objects"]
               if not o.get("revoked") and not o.get("x_mitre_deprecated")]
    by_id = {o["id"]: o for o in objects}
    ext = lambda o: next(r for r in o["external_references"] if r["source_name"] == "mitre-attack")
    mitigations = defaultdict(list)
    for r in objects:
        if r["type"] == "relationship" and r["relationship_type"] == "mitigates" and \
                r["source_ref"] in by_id and r["target_ref"] in by_id:
            mitigations[r["target_ref"]].append(r)
    for o in sorted((o for o in objects if o["type"] == "attack-pattern"), key=lambda o: ext(o)["external_id"]):
        tid = ext(o)["external_id"]
        tactics = [p["phase_name"].replace("-", " ") for p in o.get("kill_chain_phases", [])]
        meta = {"url": ext(o)["url"], "modified": o["modified"][:10]}
        title = f"MITRE ATT&CK {tid}: {o['name']}"
        yield f"attack-{tid}", title, "Description", f"Tactics: {', '.join(tactics)}.\n\n{strip_markup(o['description'])}", meta
        rows = sorted((ext(by_id[r["source_ref"]])["external_id"], by_id[r["source_ref"]]["name"],
                       strip_markup(r.get("description", ""))) for r in mitigations[o["id"]])
        if rows:
            yield f"attack-{tid}", title, "Mitigations", "\n\n".join(f"{m} {name}: {d}" for m, name, d in rows), meta


def best_cvss(metrics):
    """Önce yeni sürüm, aynı sürümde NVD'nin kendi (Primary) puanı."""
    for name in ("cvssMetricV40", "cvssMetricV31", "cvssMetricV30", "cvssMetricV2"):
        rows = sorted(metrics.get(name, []), key=lambda m: m["type"] != "Primary")
        if rows:
            d = rows[0]["cvssData"]
            return f"CVSS v{d['version']} base score {d['baseScore']} ({d.get('baseSeverity') or rows[0].get('baseSeverity')}), {d['vectorString']}"
    return "CVSS: not available"


def affected_versions(cve, limit=6):
    out = []
    for c in cve.get("configurations", []):
        for node in c["nodes"]:
            for m in node["cpeMatch"]:
                if not m["vulnerable"]:
                    continue
                _, _, _, vendor, product, version = re.split(r"(?<!\\):", m["criteria"])[:6]
                span = [f"{word} {m[k]}" for k, word in (("versionStartIncluding", "from"), ("versionStartExcluding", "after"),
                                                         ("versionEndIncluding", "up to and including"), ("versionEndExcluding", "before")) if k in m]
                span = " ".join(span) or ("all versions" if version == "*" else "not specified" if version == "-" else version)
                out.append(f"{vendor} {product} ({span})".replace("\\", "").replace("_", " "))
    out = list(dict.fromkeys(out))
    return "; ".join(out[:limit]) + (f"; and {len(out) - limit} more" if len(out) > limit else "") if out else "not listed"


def read_cve(kev_path, nvd_path, stats):
    nvd = {v["cve"]["id"]: v["cve"] for v in json.load(open(nvd_path, encoding="utf-8"))["vulnerabilities"]}
    kev = json.load(open(kev_path, encoding="utf-8"))["vulnerabilities"]
    stats["kev_records"], stats["nvd_records"] = len(kev), len(nvd)
    stats["kev_missing_in_nvd"] = sorted(k["cveID"] for k in kev if k["cveID"] not in nvd)
    for k in sorted(kev, key=lambda k: k["cveID"]):
        cid, c = k["cveID"], nvd.get(k["cveID"])
        lines = [f"Vendor/product: {k['vendorProject']} {k['product']}", f"Summary: {strip_markup(k['shortDescription'])}"]
        meta = {"url": f"https://nvd.nist.gov/vuln/detail/{cid}", "kev_added": k["dateAdded"], "source_ids": ["kev"]}
        if c:
            desc = next((strip_markup(d["value"]) for d in c["descriptions"] if d["lang"] == "en"), "")
            cwe = sorted({d["value"] for w in c.get("weaknesses", []) for d in w["description"] if d["value"].startswith("CWE-")})
            lines += [f"NVD description: {desc}", best_cvss(c.get("metrics", {})), f"Weakness: {', '.join(cwe) or 'not listed'}",
                      f"Affected versions: {affected_versions(c)}", f"Published: {c['published'][:10]}"]
            meta.update(published=c["published"][:10], modified=c["lastModified"][:10], source_ids=["kev", "nvd"])
        lines += [f"Known exploited (CISA KEV) since {k['dateAdded']}. Known ransomware use: {k.get('knownRansomwareCampaignUse', 'Unknown')}",
                  f"Required action: {strip_markup(k['requiredAction'])}"]
        yield cid, f"{cid}: {k['vulnerabilityName']}", "CVE record", "\n".join(lines), meta


# ---------------- Parçalama ----------------
def chunk_text(text, size, overlap, count):
    """Cümle ve satır sınırlarını koruyarak en çok `size` token'lık parçalar; komşular en çok `overlap` token paylaşır."""
    units = [u for u in re.split(r"(?<=[.!?;:])\s+|\n+", text) if u.strip()]
    lengths = count(units)
    pieces = []
    for u, n in zip(units, lengths):
        if n <= size:
            pieces.append((u, n))
            continue
        words, part = u.split(), []                      # çok uzun cümle: kelimelerden bölünür
        for w, wn in zip(words, count(words)):
            if part and sum(x[1] for x in part) + wn > size:
                pieces.append((" ".join(x[0] for x in part), sum(x[1] for x in part)))
                part = []
            part.append((w, wn))
        pieces.append((" ".join(x[0] for x in part), sum(x[1] for x in part)))
    chunks, current, total, fresh = [], [], 0, 0
    for u, n in pieces:
        if fresh and total + n > size:
            chunks.append(" ".join(x[0] for x in current))
            tail, t = [], 0
            for x in reversed(current):
                if t + x[1] > overlap or t + x[1] + n > size:
                    break
                tail.insert(0, x)
                t += x[1]
            current, total, fresh = tail, t, 0
        current.append((u, n))
        total, fresh = total + n, fresh + 1
    if fresh:
        chunks.append(" ".join(x[0] for x in current))
    return chunks


def make_chunks(documents, size, cfg, count):
    ck, limit = cfg["chunking"], cfg["embedding"]["max_tokens"] - 2       # 2: [CLS] ve [SEP]
    patterns = [re.compile(p, re.I) for p in cfg["injection_patterns"]]
    chunks, excluded, number = [], [], Counter()
    for doc_id, source_id, title, section, text, meta in documents:
        header = title if section in ("", "CVE record") else f"{title} - {section}"
        for part in [text] if section == "CVE record" else chunk_text(text, size, ck["overlap"], count):
            number[doc_id] += 1
            c = {"chunk_id": f"{doc_id}#{number[doc_id]:03d}", "doc_id": doc_id, "source_id": source_id, "title": title,
                 "section": section, "text": part, **meta}
            c["embed_text"] = f"{header}\n{part}"
            hit = next((p.pattern for p in patterns if p.search(c["embed_text"])), None)
            if hit:
                excluded.append({"size": size, "chunk_id": c["chunk_id"], "reason": hit, "text": part[:300]})
            else:
                chunks.append(c)
    for c, body, full in zip(chunks, count([c["text"] for c in chunks]), count([c["embed_text"] for c in chunks])):
        c["tokens"], c["embed_tokens"] = body, full
    long = [c["chunk_id"] for c in chunks if c["embed_tokens"] > limit]
    if any(not i.startswith("CVE-") for i in long):
        sys.exit(f"[DUR] Belge parçası modelin token sınırını aşıyor: {[i for i in long if not i.startswith('CVE-')][:5]}")
    kept = [c for c in chunks if c["tokens"] >= ck["min_tokens"]]
    if len({c["chunk_id"] for c in kept}) != len(kept):
        sys.exit("[DUR] Yinelenen chunk_id.")
    # Uzun CVE kaydı bölünmez: tam metin saklanır, yalnız embedding ilk 512 token'dan hesaplanır
    return kept, excluded, len(chunks) - len(kept), long


def main():
    sys.stdout.reconfigure(encoding="utf-8", line_buffering=True)
    ap = argparse.ArgumentParser(description="Aşama 11 - RAG indekslerini kurar")
    ap.add_argument("--config", default="configs/rag.yaml")
    ap.add_argument("--check", action="store_true", help="Yeniden kurar ve öncekiyle karşılaştırır; dosya yazmaz.")
    args = ap.parse_args()
    t0 = time.time()
    missing = [p for p in ("faiss", "sentence_transformers", "pypdf") if importlib.util.find_spec(p) is None]
    if missing:
        sys.exit(f"[HATA] Eksik paket: {missing}. Önce: .venv\\Scripts\\python -m pip install -r requirements.txt")
    with open(args.config, "rb") as f:
        cfg_bytes = f.read()
    cfg = yaml.safe_load(cfg_bytes.decode("utf-8"))
    emb = cfg["embedding"]
    if args.check != os.path.exists(MANIFEST):
        sys.exit("[DUR] Karşılaştırılacak indeks yok; önce --check olmadan çalıştır." if args.check else
                 f"[DUR] {MANIFEST} zaten var; indeks bir kez kurulur. Denetlemek için --check kullan.")

    # ---------------- 1. Snapshot ----------------
    print("[1/4] Snapshot denetleniyor...")
    snap = read_json(SNAPSHOT)
    bad = [r["source_id"] for r in snap["sources"] if not os.path.exists(r["file"]) or sha256_file(r["file"]) != r["sha256"]]
    if bad or [r["url"] for r in snap["sources"]] != [s["url"] for s in cfg["sources"]]:
        sys.exit(f"[DUR] Snapshot eksik, değişmiş ya da kaynak listesi farklı: {bad}")
    src = {r["source_id"]: r for r in snap["sources"]}
    css = {s["id"]: s.get("container_class") for s in cfg["sources"]}

    # ---------------- 2. Okuma ----------------
    print("[2/4] Kaynaklar okunuyor...")
    documents, stats = [], {}
    readers = {"attack": read_attack, "rfc": read_rfc, "markdown": read_markdown, "pdf": read_pdf}
    for sid, r in src.items():
        if r["type"] == "nvd":
            continue                                     # KEV ile birlikte okunur
        rows = read_cve(r["file"], src["nvd"]["file"], stats) if r["type"] == "kev" else \
            read_html(r["file"], r, css[sid]) if r["type"] == "html" else readers[r["type"]](r["file"], r)
        rows = [(d, sid, t, sec, text, meta) for d, t, sec, text, meta in rows]
        if not rows:
            sys.exit(f"[DUR] {sid}: hiç metin okunamadı.")
        documents += rows
        print(f"  {sid}: {len(rows)} bölüm")

    # ---------------- 3. Parçalar ve embedding ----------------
    print(f"[3/4] Embedding modeli: {emb['model']} (ilk çalıştırmada indirilir)")
    import faiss
    import sentence_transformers
    import torch
    import transformers
    transformers.logging.set_verbosity_error()           # "512 token'dan uzun" uyarısı: sayım sırasında beklenir
    model = sentence_transformers.SentenceTransformer(emb["model"], revision=emb["revision"], device=emb["device"])
    if model.max_seq_length != emb["max_tokens"]:
        sys.exit(f"[DUR] Modelin token sınırı {model.max_seq_length}, ayarda {emb['max_tokens']}.")

    def count(texts):
        return [len(x) for x in model.tokenizer(texts, add_special_tokens=False)["input_ids"]] if texts else []

    results, all_excluded = [], []
    for size in cfg["chunking"]["sizes"]:
        chunks, excluded, short, long = make_chunks(documents, size, cfg, count)
        print(f"  boyut {size}: {len(chunks):,} parça, embedding hesaplanıyor...")
        t1 = time.time()
        vectors = model.encode([c["embed_text"] for c in chunks], batch_size=emb["batch_size"], normalize_embeddings=True,
                               convert_to_numpy=True, show_progress_bar=True).astype("float32")
        if not np.isfinite(vectors).all() or np.abs(np.linalg.norm(vectors, axis=1) - 1).max() > 1e-3:
            sys.exit("[DUR] Embedding'lerde geçersiz değer var.")
        data = "".join(json.dumps(c, ensure_ascii=False, sort_keys=True) + "\n" for c in chunks).encode("utf-8")
        folder = f"{cfg['index']['dir']}_{size}"
        results.append({"size": size, "folder": folder, "data": data, "vectors": vectors, "info": {
            "chunk_size": size, "folder": folder, "n_chunks": len(chunks), "dim": int(vectors.shape[1]),
            "chunks_sha256": hashlib.sha256(data).hexdigest(), "n_excluded_injection": len(excluded), "n_too_short": short,
            "cve_embedding_truncated": long, "chunks_by_source": dict(Counter(c["source_id"] for c in chunks)),
            "median_tokens": float(np.median([c["tokens"] for c in chunks])), "embedding_s": round(time.time() - t1, 1)}})
        all_excluded += excluded

    # ---------------- 4. Karşılaştırma ya da yazma ----------------
    if args.check:
        print("[4/4] Önceki indeksle karşılaştırılıyor...")
        old, same = {i["chunk_size"]: i for i in read_json(MANIFEST)["indexes"]}, True
        for r in results:
            o = old[r["size"]]
            files_ok = all(sha256_file(f"{r['folder']}/{n}") == o[k] for n, k in
                           (("chunks.jsonl", "chunks_sha256"), ("index.faiss", "index_sha256")))
            text_ok, diff = r["info"]["chunks_sha256"] == o["chunks_sha256"], None
            if files_ok and text_ok:
                idx = faiss.read_index(f"{r['folder']}/index.faiss")
                diff = float(np.abs(idx.reconstruct_n(0, idx.ntotal) - r["vectors"]).max())
            ok = files_ok and text_ok and diff <= 1e-4
            same &= ok
            print(f"  boyut {r['size']}: dosyalar {'aynı' if files_ok else 'DEĞİŞMİŞ'}, metinler {'aynı' if text_ok else 'FARKLI'}, "
                  f"en büyük embedding farkı {diff if diff is None else format(diff, '.1e')}")
        if not same:
            sys.exit("[DUR] Yeniden kurulan indeks öncekiyle aynı değil. Hiçbir dosya değiştirilmedi.")
        print(f"[OK] İndeksler yeniden üretilebiliyor. Hiçbir dosya değiştirilmedi ({time.time() - t0:.0f} sn)")
        return

    print("[4/4] Dosyalar...")
    for r in results:
        if git("check-ignore", f"{r['folder']}/index.faiss") is None:
            sys.exit(f"[DUR] {r['folder']} Git tarafından yok sayılmıyor.")
        os.makedirs(r["folder"], exist_ok=True)
        with open(f"{r['folder']}/chunks.jsonl", "wb") as f:
            f.write(r["data"])
        index = faiss.IndexFlatIP(r["info"]["dim"])
        index.add(r["vectors"])
        faiss.write_index(index, f"{r['folder']}/index.faiss")
        r["info"]["index_sha256"] = sha256_file(f"{r['folder']}/index.faiss")
    with open(f"{OUT_DIR}/excluded_chunks.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, ["size", "chunk_id", "reason", "text"], lineterminator="\n")
        w.writeheader()
        w.writerows(all_excluded)
    now = datetime.now(timezone.utc)
    run_id, infos = now.strftime("rag_index_%Y%m%dT%H%M%SZ"), [r["info"] for r in results]
    versions = {"python": sys.version.split()[0], "numpy": np.__version__, "torch": torch.__version__, "faiss": faiss.__version__,
                "sentence_transformers": sentence_transformers.__version__, "transformers": transformers.__version__}
    names = list(src)
    names.remove("nvd")
    report = [
        "# Aşama 11 - RAG indeks raporu", "",
        f"Run `{run_id}` · snapshot `{snap['run_id']}` · model `{emb['model']}` (revision `{emb['revision'][:12]}`)", "",
        "| | " + " | ".join(f"Boyut {i['chunk_size']}" for i in infos) + " |", "|---|" + "---|" * len(infos),
        *("| " + label + " | " + " | ".join(str(f(i)) for i in infos) + " |" for label, f in (
            ("Parça sayısı", lambda i: f"{i['n_chunks']:,}"), ("Medyan token", lambda i: f"{i['median_tokens']:.0f}"),
            ("Talimat süzgecine takılan", lambda i: i["n_excluded_injection"]), ("Çok kısa olduğu için atılan", lambda i: i["n_too_short"]),
            ("Embedding'i 512 token'da kesilen CVE", lambda i: len(i["cve_embedding_truncated"])),
            ("Embedding süresi (sn)", lambda i: i["embedding_s"]))),
        "", "## Kaynağa göre parça sayısı", "",
        "| Kaynak | " + " | ".join(f"Boyut {i['chunk_size']}" for i in infos) + " |", "|---|" + "---|" * len(infos),
        *("| " + ("kev + nvd" if n == "kev" else n) + " | " + " | ".join(str(i["chunks_by_source"].get(n, 0)) for i in infos) + " |" for n in names),
        "", f"KEV kaydı: {stats['kev_records']:,} · NVD kaydı: {stats['nvd_records']:,} · "
            f"NVD karşılığı olmayan KEV: {len(stats['kev_missing_in_nvd'])}", ""]
    with open(f"{OUT_DIR}/index_report.md", "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(report))
    # En son yazılır: varlığı indekslerin eksiksiz olduğunu gösterir
    write_json({"run_id": run_id, "created_at_utc": now.isoformat(timespec="seconds"), "git_commit": git("rev-parse", "HEAD"),
                "git_dirty_tracked": bool(git("status", "--porcelain", "--untracked-files=no")),
                "config_sha256": hashlib.sha256(cfg_bytes).hexdigest(), "seed": None, "snapshot_run_id": snap["run_id"],
                "embedding": emb, "index_type": cfg["index"]["type"], "indexes": infos, "cve_stats": stats,
                "hardware": hardware(), "versions": versions, "elapsed_s": round(time.time() - t0, 1)}, MANIFEST)
    print("\n".join(report[2:]))
    print(f"[OK] {MANIFEST} ve {OUT_DIR}/index_report.md yazıldı ({time.time() - t0:.0f} sn)")


if __name__ == "__main__":
    main()
