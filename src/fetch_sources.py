"""
Aşama 11 - RAG kaynaklarının dondurulmuş kopyası (protokol Bölüm 11)

configs/rag.yaml içindeki kaynakları bir kez indirir. Belgeler knowledge/raw/ altında (Git dışında), adres, sürüm, lisans,
indirme tarihi ve SHA-256 değerleri knowledge/source_manifest.csv içinde tutulur. Kaynaklar sonradan değişebileceği için
deneylerde internet değil, bu kopya kullanılır.

Kullanım:
    python src/fetch_sources.py            # indirir; yarım kalırsa aynı komut eksikleri tamamlar
    python src/fetch_sources.py --check    # indirmez; dosyaların manifestle aynı olduğunu denetler

configs/rag.yaml'da "manual: true" olan belgeler betikle indirilmez: site betikleri reddediyor. Belge tarayıcıdan indirilip betiğin
yazdığı yola kaydedilir; betik içeriğini denetler ve manifeste retrieval=manual olarak işler.

Manifest yazıldıktan sonra betik hiçbir dosyayı değiştirmez, yalnız denetler.
Çıktılar: knowledge/raw/*, knowledge/source_manifest.csv, results/11_rag/snapshot_manifest.json
"""
import argparse
import csv
import hashlib
import json
import os
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone

import yaml

from preprocess import read_json, write_json
from split_data import git, hardware, sha256_file

EXT = {"attack": "json", "kev": "json", "nvd": "json", "pdf": "pdf", "html": "html", "rfc": "txt", "markdown": "md"}
FIELDS = ["source_id", "type", "publisher", "title", "version", "published", "url", "license", "last_modified",
          "retrieved_at_utc", "file", "bytes", "sha256", "retrieval"]
SNAPSHOT = "results/11_rag/snapshot_manifest.json"


def download(url, agent, timeout):
    """En çok 3 deneme. Döner: içerik, Last-Modified başlığı."""
    for attempt in range(3):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": agent, "Accept": "*/*"})
            with urllib.request.urlopen(req, timeout=timeout) as r:
                data = r.read()
                expected = r.headers.get("Content-Length")
                if expected and not r.headers.get("Content-Encoding") and int(expected) != len(data):
                    raise OSError(f"eksik indirme: {len(data)}/{expected} bayt")
                return data, r.headers.get("Last-Modified") or ""
        except (urllib.error.URLError, OSError) as e:
            if attempt == 2:
                sys.exit(f"[DUR] İndirilemedi: {url}\n  {e}\n  İnen dosyalar duruyor; aynı komut kaldığı yerden devam eder.")
            print(f"  yeniden denenecek ({e})")
            time.sleep(10 * (attempt + 1))


def check_content(src, data):
    """Hata sayfası ya da bozuk dosya kaydedilmesin. Döner: sürüm, yayın tarihi."""
    kind, version, published = src["type"], str(src["version"]), str(src["published"])
    if kind == "pdf":
        ok = data.startswith(b"%PDF-") and b"%%EOF" in data[-2048:]
    elif kind in ("attack", "kev", "nvd"):
        doc = json.loads(data.decode("utf-8"))
        if kind == "attack":
            found = [o.get("x_mitre_version") for o in doc["objects"] if o["type"] == "x-mitre-collection"]
            ok = found == [version]
        elif kind == "kev":
            ok = doc["count"] == len(doc["vulnerabilities"]) > 0
            version, published = doc["catalogVersion"], doc["dateReleased"]
        else:
            # Tek sayfaya sığmazsa eksik veri kaydedilmez
            ok = doc["totalResults"] == len(doc["vulnerabilities"]) > 0
            version, published = f"API {doc['version']}", doc["timestamp"]
    else:
        text = data.decode("utf-8")
        mark = {"html": "</html>", "rfc": "[Page 2]", "markdown": "\n## "}[kind]
        ok = len(text) > 2000 and mark in text
    if not ok:
        sys.exit(f"[DUR] {src['id']}: içerik beklenen biçimde değil ({len(data):,} bayt). Manifeste işlenmedi.")
    return version, published


def main():
    sys.stdout.reconfigure(encoding="utf-8", line_buffering=True)
    ap = argparse.ArgumentParser(description="Aşama 11 - RAG kaynaklarını indirir ve dondurur")
    ap.add_argument("--config", default="configs/rag.yaml")
    ap.add_argument("--check", action="store_true", help="İndirmez; dosyaları manifestle karşılaştırır.")
    args = ap.parse_args()
    t0 = time.time()
    with open(args.config, "rb") as f:
        cfg_bytes = f.read()
    cfg = yaml.safe_load(cfg_bytes.decode("utf-8"))
    snap, sources = cfg["snapshot"], cfg["sources"]
    if len({s["id"] for s in sources}) != len(sources):
        sys.exit("[HATA] configs/rag.yaml içinde yinelenen kaynak kimliği var.")

    if os.path.exists(SNAPSHOT):
        man = read_json(SNAPSHOT)
        bad = [r["source_id"] for r in man["sources"] if not os.path.exists(r["file"]) or sha256_file(r["file"]) != r["sha256"]]
        if bad:
            sys.exit(f"[DUR] Snapshot dosyası eksik ya da değişmiş: {bad}. Yedekten geri koy; yeniden indirme.")
        if [r["source_id"] for r in man["sources"]] != [s["id"] for s in sources] or \
                [r["url"] for r in man["sources"]] != [s["url"] for s in sources]:
            sys.exit("[DUR] configs/rag.yaml kaynak listesi snapshot'tan farklı.")
        print(f"[OK] Snapshot tam ve değişmemiş: {len(man['sources'])} kaynak ({man['run_id']}). Hiçbir dosya değiştirilmedi.")
        return
    if args.check:
        sys.exit("[DUR] Henüz snapshot yok; önce --check olmadan çalıştır.")
    if git("check-ignore", f"{snap['raw_dir']}/x") is None:
        sys.exit(f"[DUR] {snap['raw_dir']} Git tarafından yok sayılmıyor.")

    os.makedirs(snap["raw_dir"], exist_ok=True)
    os.makedirs(os.path.dirname(SNAPSHOT), exist_ok=True)
    log_path = f"{snap['raw_dir']}/_progress.json"
    done = read_json(log_path) if os.path.exists(log_path) else {}
    waiting = []
    for i, src in enumerate(sources, 1):
        path = f"{snap['raw_dir']}/{src['id']}.{EXT[src['type']]}"
        old = done.get(src["id"])
        if old and old["url"] == src["url"] and os.path.exists(path) and sha256_file(path) == old["sha256"]:
            print(f"[{i}/{len(sources)}] {src['id']}: zaten indirilmiş")
            continue
        if src.get("manual"):
            if not os.path.exists(path):
                waiting.append((src["url"], path))
                print(f"[{i}/{len(sources)}] {src['id']}: elle indirilecek")
                continue
            with open(path, "rb") as f:
                data = f.read()
            version, published = check_content(src, data)
            modified, retrieved = "", datetime.fromtimestamp(os.path.getmtime(path), timezone.utc)
        else:
            data, modified = download(src["url"], snap["user_agent"], snap["timeout_s"])
            version, published = check_content(src, data)
            with open(path + ".tmp", "wb") as f:
                f.write(data)
            os.replace(path + ".tmp", path)
            retrieved = datetime.now(timezone.utc)
        done[src["id"]] = dict(zip(FIELDS, [
            src["id"], src["type"], src["publisher"], src["title"], version, published, src["url"], src["license"], modified,
            retrieved.isoformat(timespec="seconds"), path, len(data), hashlib.sha256(data).hexdigest(),
            "manual" if src.get("manual") else "script"]))
        write_json(done, log_path)
        print(f"[{i}/{len(sources)}] {src['id']}: {len(data):,} bayt, sürüm {version}")

    if waiting:
        sys.exit("[DUR] Diğer kaynaklar hazır. Şu belgeleri tarayıcıdan indirip yazılan yola kaydet, sonra aynı komutu çalıştır:\n"
                 + "\n".join(f"  {url}\n    -> {os.path.abspath(path)}" for url, path in waiting))
    # Bu alan eklenmeden önce betikle indirilen kaynaklar
    rows = [{**done[s["id"]], "retrieval": done[s["id"]].get("retrieval", "script")} for s in sources]
    with open(snap["manifest"], "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, FIELDS, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    now = datetime.now(timezone.utc)
    # En son yazılır: varlığı snapshot'ın eksiksiz olduğunu gösterir
    write_json({"run_id": now.strftime("rag_snapshot_%Y%m%dT%H%M%SZ"), "created_at_utc": now.isoformat(timespec="seconds"),
                "git_commit": git("rev-parse", "HEAD"),
                "git_dirty_tracked": bool(git("status", "--porcelain", "--untracked-files=no")),
                "config_sha256": hashlib.sha256(cfg_bytes).hexdigest(), "seed": None, "sources": rows,
                "hardware": hardware(), "versions": {"python": sys.version.split()[0]},
                "elapsed_s": round(time.time() - t0, 1)}, SNAPSHOT)
    print(f"[OK] {len(rows)} kaynak, {sum(r['bytes'] for r in rows) / 1e6:.1f} MB. {snap['manifest']} ve {SNAPSHOT} yazıldı "
          f"({time.time() - t0:.0f} sn)")


if __name__ == "__main__":
    main()
