"""
Dondurulmuş RAG indeksinde arama (Aşama 11). Pilot betiği ve ajanlar aynı sınıfı kullanır.
Kural: results/11_rag/retrieval_rule.md · ayarlar: configs/rag.yaml -> retrieval
"""
import json
import sys

from preprocess import read_json
from split_data import sha256_file

INDEX_MANIFEST = "results/11_rag/index_manifest.json"


def describe_observed(alert, rt):
    """Alert'teki protokol ve TCP bayraklarının metni; sayısal değerler sorguya girmez."""
    values = {e["feature"]: e["value"] for e in alert["evidence"]}
    seen = lambda f: values.get(f) is not None and values[f] >= rt["observed_threshold"]
    names = [f for f in rt["protocol_features"] if seen(f)]
    number = rt["protocol_numbers"].get(values.get("Protocol Type"))       # yalnız tam sayı eşleşir (ör. 47 -> GRE)
    if number and number not in names:
        names.append(number)
    flags = [label for f, label in rt["flag_features"].items() if seen(f)]
    parts = ([f"Observed protocols: {', '.join(names)}."] if names else []) + ([f"TCP flags: {', '.join(flags)}."] if flags else [])
    return " ".join(parts)


def build_queries(alert, mode, rt):
    cls = alert["predicted_class"]
    templates = rt["query_text"]["Benign" if cls == "Benign" else "attack"][mode]
    text = {"name": rt["class_text"][cls], "observed": describe_observed(alert, rt)}
    return [" ".join(t.format(**text).split()) for t in templates]


class Retriever:
    """Tek parça boyutunun indeksi. Dosyalar manifestten farklıysa durur."""

    def __init__(self, cfg, chunk_size, model=None):
        import faiss
        self.cfg, self.rt = cfg, cfg["retrieval"]
        info = {i["chunk_size"]: i for i in read_json(INDEX_MANIFEST)["indexes"]}[chunk_size]
        for name, key in (("chunks.jsonl", "chunks_sha256"), ("index.faiss", "index_sha256")):
            if sha256_file(f"{info['folder']}/{name}") != info[key]:
                sys.exit(f"[DUR] {info['folder']}/{name} manifestten farklı.")
        with open(f"{info['folder']}/chunks.jsonl", encoding="utf-8") as f:
            self.chunks = [json.loads(line) for line in f]
        self.index = faiss.read_index(f"{info['folder']}/index.faiss")
        if self.index.ntotal != len(self.chunks):
            sys.exit("[DUR] İndeks ile parça listesi aynı uzunlukta değil.")
        self.model = model or load_model(cfg)

    def search(self, alert, mode, k):
        """Döner: en çok k parça [{rank, score, query_no, chunk}]. İki sorguda sonuçlar sırayla alınır."""
        queries = build_queries(alert, mode, self.rt)
        vectors = self.model.encode(queries, prompt=self.cfg["embedding"]["query_prompt"], normalize_embeddings=True,
                                    convert_to_numpy=True, show_progress_bar=False).astype("float32")
        scores, ids = self.index.search(vectors, self.index.ntotal)
        hits, texts, per_doc, n_cve, position = [], set(), {}, 0, [0] * len(queries)
        while len(hits) < k and any(p < self.index.ntotal for p in position):
            for q in range(len(queries)):
                # Bu sorgunun kurallara uyan sıradaki parçası
                while position[q] < self.index.ntotal and len(hits) < k:
                    c, score = self.chunks[ids[q][position[q]]], float(scores[q][position[q]])
                    position[q] += 1
                    cve = c["doc_id"].startswith("CVE-")
                    if c["text"] in texts or per_doc.get(c["doc_id"], 0) >= self.rt["max_per_doc"] or \
                            (cve and n_cve >= self.rt["max_cve"]):
                        continue
                    texts.add(c["text"])
                    per_doc[c["doc_id"]] = per_doc.get(c["doc_id"], 0) + 1
                    n_cve += cve
                    hits.append({"rank": len(hits) + 1, "score": round(score, 6), "query_no": q + 1, "chunk": c})
                    break
        return hits


def load_model(cfg):
    from sentence_transformers import SentenceTransformer
    emb = cfg["embedding"]
    return SentenceTransformer(emb["model"], revision=emb["revision"], device=emb["device"])
