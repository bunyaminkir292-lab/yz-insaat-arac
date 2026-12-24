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

import numpy as np
from sklearn.compose import ColumnTransformer, TransformedTargetRegressor
from sklearn.ensemble import GradientBoostingRegressor, RandomForestRegressor
from sklearn.linear_model import Ridge
from sklearn.neural_network import MLPRegressor
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import FunctionTransformer, PolynomialFeatures, StandardScaler

from core.yardimci import cv_olc, model_kaydet, taban_olc, veri_yukle

# ============================================================================
# PARAMETRELER — değiştirilebilir tüm ayarlar burada toplanmıştır.
# ============================================================================
PARAMETRELER = {
    "ridge": {"alpha": 1.0},
    "log_polinom_ridge": {"degree": 2, "alpha": 1.0},
    "rastgele_orman": {"n_estimators": 250, "max_depth": 12, "min_samples_leaf": 3, "max_features": 1.0},
    "gradient_boosting": {"n_estimators": 300, "learning_rate": 0.05, "max_depth": 3, "subsample": 0.8, "min_samples_leaf": 4},
    "mlp": {
        "hidden_layer_sizes": (12,),
        "solver": "lbfgs",
        "alpha": 0.5,
        "max_iter": 2000,
        "random_state": 0,
    },
}

MODUL = "beton"
X, y, gruplar = veri_yukle(MODUL)

# 1) Ön işleme: tüm girdi sütunları sayısaldır; StandardScaler (ve log1p + StandardScaler) Pipeline içinde uygulanır.
sayi = X.select_dtypes(include="number").columns.tolist()
on_isleme = ColumnTransformer([
    ("sayi", StandardScaler(), sayi),
])
on_isleme_log = ColumnTransformer([
    ("sayi", Pipeline([
        ("log", FunctionTransformer(np.log1p)),
        ("olcek", StandardScaler()),
    ]), sayi),
])

# 2) Aday modeller
adaylar = {
    "Ridge": Pipeline([("on", on_isleme), ("model", Ridge(**PARAMETRELER["ridge"]))]),
    "Log girdi + Polinom(d=2) + Ridge": Pipeline([
        ("on", on_isleme_log),
        ("poly", PolynomialFeatures(degree=PARAMETRELER["log_polinom_ridge"]["degree"], include_bias=False)),
        ("model", Ridge(alpha=PARAMETRELER["log_polinom_ridge"]["alpha"])),
    ]),
    "Rastgele orman": Pipeline([("on", on_isleme), ("model", RandomForestRegressor(**PARAMETRELER["rastgele_orman"], random_state=0))]),
    "Gradient Boosting": Pipeline([("on", on_isleme), ("model", GradientBoostingRegressor(**PARAMETRELER["gradient_boosting"], random_state=0))]),
    "Sinir ağı (MLP + ölçekli hedef)": TransformedTargetRegressor(
        regressor=Pipeline([("on", on_isleme_log), ("model", MLPRegressor(**PARAMETRELER["mlp"]))]),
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

on_isleme_bilgi = "log1p + StandardScaler" if ("Log girdi" in secilen or "MLP" in secilen) else "StandardScaler"
model_kaydet(
    MODUL, model, X, y, cv=sonuclar[secilen], taban=taban,
    algoritma=secilen,
    parametreler={
        "on_isleme": on_isleme_bilgi,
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
