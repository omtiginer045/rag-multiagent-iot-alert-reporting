"""
Aşama 09 - süre ölçümünün yalıtılmış tekrarı

Neden: Değerlendirme koşusunda (results/09_ids/latency.csv) süre, uzun CPU hesaplarının arasında ölçüldü. Aynı modelin
grup süresi 5 ile 25 ms arasında değişti; tek kayıt, 256 kayıttan uzun sürdüğü durumlar oldu. Bu değerler model farkını
değil ölçüm koşulunu yansıtıyor olabilir. Bu betik GPU'da başka iş yokken ölçer. İlk ölçüm silinmez; ikisi de saklanır.

Ölçüm tanımı değişmedi (configs/protocol.yaml -> ids_evaluation.latency; aynı fonksiyon): 5 ısınma + 10 ölçüm, batch 1 ve 256,
CPU-GPU veri aktarımı dahil, ön işleme hariç. Eklenen iki şey (latency_isolated):
  warm_seconds   her ölçümden hemen önce GPU aynı modelle bu kadar saniye çalıştırılır (boşta saat hızı düşmesin)
  rounds         20 checkpoint'in tamamı bu kadar kez dolaşılır; turlar arası fark ölçümün kararlılığını gösterir

Model skorlarına dokunmaz. Yalnız validation'ın ilk 256 satırını girdi olarak kullanır; test okunmaz.

Kullanım:
    python src/measure_latency.py --allow-partial      # kesit checkpoint'leriyle deneme
    python src/measure_latency.py

Çıktılar (results/09_ids/): latency_isolated.csv, latency_isolated_report.md
"""
import argparse
import hashlib
import os
import subprocess
import sys
import time
from datetime import datetime, timezone

import numpy as np
import pandas as pd
import yaml

from evaluate_ids import measure_latency, when_free
from preprocess import read_json
from random_search import keep_awake
from smoke_test import load_rows
from split_data import git, hardware, sha256_file


def gpu_clock():
    """Ölçümden hemen sonraki GPU saat hızı (MHz); okunamazsa boş."""
    try:
        out = subprocess.run(["nvidia-smi", "--query-gpu=clocks.sm", "--format=csv,noheader,nounits"],
                             capture_output=True, text=True, timeout=10)
        return int(out.stdout.split()[0])
    except (OSError, ValueError, IndexError, subprocess.TimeoutExpired):
        return None


def main():
    ap = argparse.ArgumentParser(description="Aşama 09: GPU boştayken süre ölçümü. Test okunmaz.")
    ap.add_argument("--config", default="configs/protocol.yaml")
    ap.add_argument("--allow-partial", action="store_true", help="Kesit checkpoint'leriyle deneme.")
    args = ap.parse_args()
    t0 = time.time()

    import pyarrow.parquet as pq
    import training                                # noqa: F401  torch'tan önce: deterministik CUDA ayarını yapar
    import torch
    from models import build_model, count_parameters, to_input
    if not torch.cuda.is_available():
        sys.exit("[HATA] GPU görünmüyor. Sürücüyü kontrol et.")
    device = torch.device("cuda")

    with open(args.config, "rb") as f:
        cfg_bytes = f.read()
    cfg = yaml.safe_load(cfg_bytes.decode("utf-8"))
    lat, extra = cfg["ids_evaluation"]["latency"], cfg["latency_isolated"]
    tail = "_sample" if args.allow_partial else ""
    out_dir = f"results/09_ids{tail}"
    lock = read_json(f"results/08_final{tail}/checkpoint_manifest.json" if tail else "artifacts/checkpoint_manifest.json")
    man = read_json(f"results/05_preprocess_v2{tail}/preprocess_manifest.json")
    features = read_json(f"artifacts/preprocess_v2{tail}/feature_order.json")
    if lock["split_hash"] != man["split_hash"] or lock["preprocess_params_sha256"] != man["params_sha256"]:
        sys.exit("[DUR] Checkpoint kilidi bu ön işlemeye ait değil.")
    ckpts = lock["checkpoints"]
    changed = [c["checkpoint"] for c in ckpts if not os.path.exists(c["checkpoint"]) or sha256_file(c["checkpoint"]) != c["sha256"]]
    if changed:
        sys.exit(f"[DUR] Kayıp ya da değişmiş checkpoint: {changed}")

    size = max(lat["batch_sizes"])
    (X, _), _ = load_rows(pq, man["files"]["val.parquet"]["path"], features, np.arange(size))
    X = torch.from_numpy(X)
    keep_awake()
    rows = []
    for rnd in range(1, extra["rounds"] + 1):
        for c in ckpts:
            name = c["model"]
            saved = torch.load(c["checkpoint"], map_location="cpu", weights_only=True)
            if saved["features"] != features:
                sys.exit(f"[DUR] {c['checkpoint']}: feature sırası bu veriyle aynı değil.")
            model = build_model(name, saved["config"], len(features), saved["n_classes"]).to(device)
            model.load_state_dict(saved["state_dict"])
            model.eval()
            for batch in lat["batch_sizes"]:
                warm = X.to(device)
                end = time.perf_counter() + extra["warm_seconds"]
                with torch.inference_mode():
                    while time.perf_counter() < end:
                        torch.softmax(model(to_input(name, warm)), 1).cpu()
                row = measure_latency(model, name, X, {**lat, "batch_sizes": [batch]}, device)[0]
                rows.append({"round": rnd, "model": name, "seed": c["seed"], "n_params": count_parameters(model),
                             "file_bytes": os.path.getsize(c["checkpoint"]), **row, "gpu_clock_mhz": gpu_clock()})
            del model, saved
        print(f"      tur {rnd}/{extra['rounds']} bitti ({(time.time() - t0) / 60:.1f} dk)")

    table = pd.DataFrame(rows)
    summary = []
    for (name, batch), g in table.groupby(["model", "batch_size"], sort=False):
        per_round = g.groupby("round")["batch_ms_p50"].mean()
        summary.append({"model": name, "batch": batch, "parametre": int(g["n_params"].iloc[0]),
                        "dosya KB": round(g["file_bytes"].mean() / 1024, 1),
                        "p50 ms/batch": round(g["batch_ms_p50"].mean(), 3), "p95 ms/batch": round(g["batch_ms_p95"].mean(), 3),
                        "ms/örnek": round(g["ms_per_sample"].mean(), 4), "örnek/s": f"{g['samples_per_s'].mean():,.0f}",
                        "turların p50 aralığı": f"{per_round.min():.3f}–{per_round.max():.3f}",
                        "en düşük–en yüksek p50": f"{g['batch_ms_p50'].min():.3f}–{g['batch_ms_p50'].max():.3f}"})
    os.makedirs(out_dir, exist_ok=True)
    when_free(lambda path: table.to_csv(path, index=False, float_format="%.6f"), f"{out_dir}/latency_isolated.csv")
    now, dirty = datetime.now(timezone.utc), bool(git("status", "--porcelain", "--untracked-files=no"))
    clock = table["gpu_clock_mhz"].dropna()
    report = [
        "# Süre ölçümü (Aşama 09, yalıtılmış tekrar)" + (" — KESİT DENEMESİ" if tail else ""), "",
        f"- Run ID: `{now.strftime('latency_%Y%m%dT%H%M%SZ')}` | Git commit: `{git('rev-parse', 'HEAD')}` | "
        f"Commit edilmemiş değişiklik: {'VAR' if dirty else 'yok'}",
        f"- Checkpoint kilidi: `{lock['run_id']}` | Split hash: `{lock['split_hash']}` | Seed'ler: {lock['seeds']}",
        f"- Config SHA-256: `{hashlib.sha256(cfg_bytes).hexdigest()}`",
        f"- Cihaz: {torch.cuda.get_device_name(0)} | PyTorch {torch.__version__} | Donanım: {hardware()}",
        "- GPU saat hızı (ölçümden hemen sonra): "
        + (f"{clock.min():.0f}–{clock.max():.0f} MHz" if len(clock) else "okunamadı"),
        "- Test seti: okunmadı", "", pd.DataFrame(summary).to_markdown(index=False), "",
        f"{extra['rounds']} tur; her turda {extra['warm_seconds']} saniye ön çalıştırma, {lat['warmup']} ısınma ve "
        f"{lat['repeats']} ölçüm. Değerler seed ve turların ortalamasıdır. CPU-GPU veri aktarımı dahil, ön işleme hariç.", "",
        "İlk ölçüm (`latency.csv`) uzun CPU hesaplarının arasında yapıldığı için kararsızdı; silinmedi, tezde bu tablo kullanılır.", ""]
    path = f"{out_dir}/latency_isolated_report.md"
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(report))
    print(f"[OK] Rapor: {path} ({(time.time() - t0) / 60:.1f} dk)")


if __name__ == "__main__":
    main()
