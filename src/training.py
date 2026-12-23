"""
Ortak eğitim yardımcıları (Aşama 06 denemesi; Aşama 07-08 eğitimleri de bunları kullanacak).

Loss ağırlıksız CrossEntropyLoss'tur; sınıf ağırlığı, yeniden örnekleme ve dengeli batch yoktur (protokol Bölüm 05).
L2, Adam'ın weight_decay alanıyla uygulanır: gradyana l2 * w eklenir, yani loss'a (l2 / 2) * ||w||^2 eklemekle aynıdır.
Bias ve batch normalization parametrelerine uygulanmaz.
"""
import os
import random

os.environ.setdefault("CUBLAS_WORKSPACE_CONFIG", ":4096:8")   # CUDA başlamadan önce: deterministik LSTM/GRU

import numpy as np
import torch
from sklearn.metrics import f1_score
from torch import nn

from models import to_input


def set_seed(seed):
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    torch.backends.cudnn.benchmark = False
    torch.use_deterministic_algorithms(True, warn_only=True)


def make_optimizer(model, lr, l2):
    params = list(model.parameters())
    return torch.optim.Adam([{"params": [p for p in params if p.ndim > 1], "weight_decay": l2},
                             {"params": [p for p in params if p.ndim <= 1], "weight_decay": 0.0}], lr=lr)


def train_step(model, name, xb, yb, optimizer, clipnorm):
    """Tek güncelleme. Loss'u ve kırpmadan önceki gradyan normunu GPU'da bırakarak döner."""
    optimizer.zero_grad(set_to_none=True)
    loss = nn.functional.cross_entropy(model(to_input(name, xb)), yb)
    loss.backward()
    norm = nn.utils.clip_grad_norm_(model.parameters(), clipnorm)
    optimizer.step()
    return loss.detach(), norm.detach()


def train_epoch(model, name, X, y, optimizer, batch_size, clipnorm, generator, device):
    """Bir epoch eğitir; ortalama loss ve en büyük gradyan normunu döner. Sonlu olmayan değerde hata verir."""
    model.train()
    losses, norms = [], []
    for idx in torch.randperm(len(y), generator=generator).split(batch_size):
        if len(idx) == 1:        # batch normalization tek satırla eğitilemez; yalnız son batch'te olabilir
            continue
        loss, norm = train_step(model, name, X[idx].to(device), y[idx].to(device), optimizer, clipnorm)
        losses.append(loss)
        norms.append(norm)
    losses, norms = torch.stack(losses), torch.stack(norms)
    if not (torch.isfinite(losses).all() and torch.isfinite(norms).all()):
        raise FloatingPointError(f"{name}: loss ya da gradyan sonlu değil (NaN/Inf).")
    return losses.mean().item(), norms.max().item()


@torch.inference_mode()
def predict_logits(model, name, X, batch_size, device):
    model.eval()
    return torch.cat([model(to_input(name, xb.to(device))).cpu() for xb in X.split(batch_size)])


def evaluate(logits, y, n_classes):
    """Loss ve Macro-F1 bütün satırlardan tek seferde hesaplanır; batch ortalaması alınmaz."""
    pred = logits.argmax(1).numpy()
    return {"loss": nn.functional.cross_entropy(logits.double(), y).item(),
            "macro_f1": float(f1_score(y.numpy(), pred, labels=list(range(n_classes)), average="macro",
                                       zero_division=0))}
