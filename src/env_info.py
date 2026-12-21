"""Aşama 02 - Ortam kaydı. Kullanım: python src/env_info.py  -> results/env_info.json"""
import json
import os
import platform
import subprocess
import sys
from datetime import datetime, timezone
from importlib import metadata

PKGS = ["numpy", "pandas", "scikit-learn", "tensorflow", "keras", "keras-tuner",
        "torch", "matplotlib", "seaborn", "faiss-cpu", "google-genai", "jsonschema"]


def run(cmd):
    try:
        return subprocess.check_output(cmd, shell=True, text=True, stderr=subprocess.DEVNULL).strip()
    except Exception:
        return None


def ram_gb():
    try:
        import psutil
        return round(psutil.virtual_memory().total / 1e9, 2)
    except ImportError:
        return None


info = {
    "recorded_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    "os": platform.platform(),
    "python": sys.version.split()[0],
    "cpu": platform.processor() or platform.machine(),
    "cpu_count": os.cpu_count(),
    "ram_gb": ram_gb(),
    "gpu": run("nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv,noheader"),
    "cuda": run("nvcc --version | tail -n 1"),
    "git_commit": run("git rev-parse HEAD"),
    "packages": {},
}
for p in PKGS:
    try:
        info["packages"][p] = metadata.version(p)
    except metadata.PackageNotFoundError:
        pass

os.makedirs("results", exist_ok=True)
with open("results/env_info.json", "w", encoding="utf-8") as f:
    json.dump(info, f, indent=2, ensure_ascii=False)
print(json.dumps(info, indent=2, ensure_ascii=False))
