"""
Aşama 06 - Dört derin öğrenme modeli: DNN, 1D-CNN, LSTM, GRU (protokol Bölüm 06-07)

    model = build_model("LSTM", cfg, n_features=39, n_classes=8)
    logits = model(to_input("LSTM", X))        # X: (N, F) float32

Softmax ve loss: forward() softmax'tan önceki değerleri (logit) döner. torch.nn.CrossEntropyLoss softmax'ı
kendi içinde uygular; modelin sonuna ayrıca softmax koymak onu iki kez uygulamak olurdu. Olasılık gerektiğinde
torch.softmax(logits, 1) kullanılır. Etiketler tam sayı koddur (sparse categorical cross-entropy karşılığı).

Girdi: DNN için (N, F); 1D-CNN, LSTM ve GRU için (N, F, 1). F ekseni feature sırasıdır, zaman adımı DEĞİLDİR;
bu üç model feature-axis baseline'dır.

cfg alanları:
    ortak    : activation (relu/gelu/elu), batch_norm, dropout
    DNN      : units [katman başına]
    1D-CNN   : filters [blok başına], kernel (tek sayı), dense
    LSTM/GRU : layers, units, dense
Dropout protokol şablonundaki gibi tek yerdedir: çıktı katmanından hemen önce. LSTM/GRU'da recurrent dropout yoktur;
iç aktivasyonlar tanh/sigmoid sabittir. batch_norm Dense/Conv katmanlarına uygulanır.
"""
import torch
from torch import nn

ACTIVATIONS = {"relu": nn.ReLU, "gelu": nn.GELU, "elu": nn.ELU}
COMMON = {"activation", "batch_norm", "dropout"}
KEYS = {"DNN": COMMON | {"units"},
        "1D-CNN": COMMON | {"filters", "kernel", "dense"},
        "LSTM": COMMON | {"layers", "units", "dense"},
        "GRU": COMMON | {"layers", "units", "dense"}}


def dense_block(n_in, n_out, cfg):
    norm = [nn.BatchNorm1d(n_out)] if cfg["batch_norm"] else []
    return nn.Sequential(nn.Linear(n_in, n_out), *norm, ACTIVATIONS[cfg["activation"]]())


class DNN(nn.Module):
    def __init__(self, cfg, n_features, n_classes):
        super().__init__()
        sizes = [n_features, *cfg["units"]]
        self.body = nn.Sequential(*[dense_block(a, b, cfg) for a, b in zip(sizes, sizes[1:])])
        self.dropout = nn.Dropout(cfg["dropout"])
        self.output = nn.Linear(sizes[-1], n_classes)

    def forward(self, x):                                   # (N, F)
        return self.output(self.dropout(self.body(x)))


class CNN1D(nn.Module):
    def __init__(self, cfg, n_features, n_classes):
        super().__init__()
        sizes, blocks = [1, *cfg["filters"]], []
        for a, b in zip(sizes, sizes[1:]):
            blocks.append(nn.Conv1d(a, b, cfg["kernel"], padding="same"))
            if cfg["batch_norm"]:
                blocks.append(nn.BatchNorm1d(b))
            blocks.append(ACTIVATIONS[cfg["activation"]]())
        self.body = nn.Sequential(*blocks)
        self.head = dense_block(sizes[-1], cfg["dense"], cfg)
        self.dropout = nn.Dropout(cfg["dropout"])
        self.output = nn.Linear(cfg["dense"], n_classes)

    def forward(self, x):                                   # (N, F, 1)
        h = self.body(x.transpose(1, 2)).mean(dim=2)        # Conv1d (N, kanal, F) ister; global average pooling
        return self.output(self.dropout(self.head(h)))


class Recurrent(nn.Module):
    def __init__(self, cell, cfg, n_features, n_classes):
        super().__init__()
        self.body = cell(input_size=1, hidden_size=cfg["units"], num_layers=cfg["layers"], batch_first=True)
        self.head = dense_block(cfg["units"], cfg["dense"], cfg)
        self.dropout = nn.Dropout(cfg["dropout"])
        self.output = nn.Linear(cfg["dense"], n_classes)

    def forward(self, x):                                   # (N, F, 1)
        h, _ = self.body(x)                                 # ara katmanlar bütün diziyi aktarır
        return self.output(self.dropout(self.head(h[:, -1])))   # son katmandan yalnız son adım


def build_model(name, cfg, n_features, n_classes):
    if name not in KEYS:
        raise ValueError(f"Bilinmeyen model: {name}")
    if set(cfg) != KEYS[name]:
        raise ValueError(f"{name} ayarları hatalı. Eksik: {KEYS[name] - set(cfg)}, fazla: {set(cfg) - KEYS[name]}")
    if name == "DNN":
        return DNN(cfg, n_features, n_classes)
    if name == "1D-CNN":
        return CNN1D(cfg, n_features, n_classes)
    return Recurrent(nn.LSTM if name == "LSTM" else nn.GRU, cfg, n_features, n_classes)


def to_input(name, X):
    """(N, F) matrisini modelin beklediği şekle getirir."""
    return X if name == "DNN" else X.unsqueeze(-1)


def count_parameters(model):
    return sum(p.numel() for p in model.parameters() if p.requires_grad)


def summary(name, cfg, model, n_features, n_classes, device):
    """Katman, çıktı şekli ve parametre sayısı tablosu (metin)."""
    rows, hooks = [], []

    def hook(label):
        def record(module, _, out):
            out = out[0] if isinstance(out, tuple) else out
            own = sum(p.numel() for p in module.parameters() if p.requires_grad)
            rows.append(f"{label:<14}{type(module).__name__:<14}{str(['N', *out.shape[1:]]):<20}{own:>12,}")
        return record

    for label, module in model.named_modules():
        if not list(module.children()):
            hooks.append(module.register_forward_hook(hook(label)))
    was_training = model.training
    model.eval()
    x = to_input(name, torch.zeros(2, n_features, device=device))
    with torch.inference_mode():
        out = model(x)
    model.train(was_training)
    for h in hooks:
        h.remove()
    axis = "" if name == "DNN" else "F ekseni feature sırasıdır, zaman adımı değildir (feature-axis baseline).\n"
    return (f"Model: {name}\nAyarlar: {cfg}\nGirdi: {['N', *x.shape[1:]]} | Çıktı: {['N', *out.shape[1:]]}\n{axis}\n"
            f"{'katman':<14}{'tür':<14}{'çıktı şekli':<20}{'parametre':>12}\n" + "-" * 60 + "\n" + "\n".join(rows)
            + "\n" + "-" * 60 + f"\nEğitilebilir parametre: {count_parameters(model):,}\n"
            f"Çıktı {n_classes} logit'tir; softmax CrossEntropyLoss içinde ve tahmin sırasında uygulanır.\n")
