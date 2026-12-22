# -*- coding: utf-8 -*-
"""
BETON MODÜLÜ — Beton Dayanımı Tahmini.

Çalıştırma (depo klasöründen):   python modules/beton/train.py
Üretir:  modules/beton/model/model.joblib  ve  modules/beton/model/meta.json
Test:    python tools/test_modul.py beton
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from sklearn.compose import ColumnTransformer, TransformedTargetRegressor
from sklearn.ensemble import GradientBoostingRegressor, RandomForestRegressor
from sklearn.linear_model import Ridge
from sklearn.neural_network import MLPRegressor
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

from core.yardimci import cv_olc, model_kaydet, taban_olc, veri_yukle

# ============================================================================
# PARAMETRELER — değiştirilebilir tüm ayarlar burada toplanmıştır.
# ============================================================================
PARAMETRELER = {
    "ridge": {"alpha": 1.0},
    "rastgele_orman": {"n_estimators": 250, "max_depth": 14, "min_samples_leaf": 2, "max_features": 1.0},
    "gradient_boosting": {"n_estimators": 250, "learning_rate": 0.05, "max_depth": 4, "subsample": 0.85, "min_samples_leaf": 3},
    "mlp": {
        "hidden_layer_sizes": (16, 8),
        "alpha": 0.01,
        "learning_rate_init": 0.01,
        "max_iter": 2000,
        "early_stopping": True,
        "random_state": 0,
    },
}

MODUL = "beton"
X, y, gruplar = veri_yukle(MODUL)

# 1) Ön işleme: tüm girdi sütunları sayısaldır; StandardScaler Pipeline içinde uygulanır.
sayi = X.select_dtypes(include="number").columns.tolist()
on_isleme = ColumnTransformer([
    ("sayi", StandardScaler(), sayi),
])

# 2) Aday modeller
adaylar = {
    "Ridge": Pipeline([("on", on_isleme), ("model", Ridge(**PARAMETRELER["ridge"]))]),
    "Rastgele orman": Pipeline([("on", on_isleme), ("model", RandomForestRegressor(**PARAMETRELER["rastgele_orman"], random_state=0))]),
    "Gradient Boosting": Pipeline([("on", on_isleme), ("model", GradientBoostingRegressor(**PARAMETRELER["gradient_boosting"], random_state=0))]),
    "Sinir ağı (MLP + ölçekli hedef)": TransformedTargetRegressor(
        regressor=Pipeline([("on", on_isleme), ("model", MLPRegressor(**PARAMETRELER["mlp"]))]),
        transformer=StandardScaler(),
    ),
}

print("--- Taban ---")
taban = taban_olc(MODUL, X, y, gruplar)
sonuclar = {}
for ad, model in adaylar.items():
    print(f"--- {ad} ---")
    sonuclar[ad] = cv_olc(MODUL, model, X, y, gruplar)

# 3) En iyi CV R² değerine sahip adayı seç, TÜM veriyle eğit ve kaydet.
secilen = max(sonuclar, key=lambda a: sonuclar[a]["r2"])
print(f"\nSeçilen model: {secilen} (CV R² = {sonuclar[secilen]['r2']:.4f})")
model = adaylar[secilen].fit(X, y)

model_kaydet(
    MODUL, model, X, y, cv=sonuclar[secilen], taban=taban,
    algoritma=secilen,
    parametreler={
        "on_isleme": "StandardScaler",
        "hedef_olceklendirme": "StandardScaler" if "ölçekli hedef" in secilen else "yok",
        "cv": "KFold(5, shuffle=True, random_state=42)",
        **PARAMETRELER,
    },
    sinirlar=[
        "Eğitim verisi 400 yapay beton numunesi içerir; farklı çimento sınıfları, agrega mineralojisi veya kür sıcaklıklarında hata büyüyebilir.",
        "Eğitim aralığının dışındaki aşırı düşük/yüksek su-bağlayıcı oranlarında veya 365 günden çok daha ileri yaşlarda tahmin güvenilmezdir.",
        "Hava sürükleyici katkı, sıkıştırma kalitesi ve laboratuvar kür koşulları gibi tabloda bulunmayan etkenler modele dahil değildir.",
    ],
)
