# -*- coding: utf-8 -*-
"""
MALİYET MODÜLÜ — İnşaat Maliyet Tahmini.

Çalıştırma (depo klasöründen):   python modules/maliyet/train.py
Üretir:  modules/maliyet/model/model.joblib  ve  modules/maliyet/model/meta.json
Test:    python tools/test_modul.py maliyet
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import numpy as np
from sklearn.compose import ColumnTransformer, TransformedTargetRegressor
from sklearn.ensemble import GradientBoostingRegressor, RandomForestRegressor
from sklearn.linear_model import LinearRegression, Ridge
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import FunctionTransformer, OneHotEncoder, StandardScaler

from core.yardimci import cv_olc, model_kaydet, taban_olc, veri_yukle

# ============================================================================
# PARAMETRELER — değiştirilebilir tüm ayarlar burada toplanmıştır.
# ============================================================================
PARAMETRELER = {
    "ridge": {"alpha": 1.0},
    "log_ridge": {"alpha": 0.1},
    "rastgele_orman": {"n_estimators": 200, "max_depth": 12, "min_samples_leaf": 2, "max_features": 1.0},
    "gradient_boosting": {"n_estimators": 200, "learning_rate": 0.05, "max_depth": 2, "subsample": 0.8, "min_samples_leaf": 5},
    "log_hedef_dene": True,  # Hedefin logaritmasını alan adaylar da denensin mi?
}

MODUL = "maliyet"
X, y, gruplar = veri_yukle(MODUL)

# 1) Ön işleme: kategorik sütunlar için OneHotEncoder, sayısal sütunlar için StandardScaler.
kategori = X.select_dtypes(exclude="number").columns.tolist()
sayi = X.select_dtypes(include="number").columns.tolist()
on_isleme = ColumnTransformer([
    ("kategori", OneHotEncoder(handle_unknown="ignore"), kategori),
    ("sayi", StandardScaler(), sayi),
])
on_isleme_log = ColumnTransformer([
    ("kategori", OneHotEncoder(handle_unknown="ignore"), kategori),
    ("sayi", Pipeline([
        ("log", FunctionTransformer(np.log1p)),
        ("olcek", StandardScaler()),
    ]), sayi),
])

# 2) Aday modeller
adaylar = {
    "Lineer": Pipeline([("on", on_isleme), ("model", LinearRegression())]),
    "Ridge": Pipeline([("on", on_isleme), ("model", Ridge(**PARAMETRELER["ridge"]))]),
    "Rastgele orman": Pipeline([("on", on_isleme), ("model", RandomForestRegressor(**PARAMETRELER["rastgele_orman"], random_state=0))]),
    "Gradient Boosting": Pipeline([("on", on_isleme), ("model", GradientBoostingRegressor(**PARAMETRELER["gradient_boosting"], random_state=0))]),
}
if PARAMETRELER["log_hedef_dene"]:
    adaylar["Lineer + log hedef"] = TransformedTargetRegressor(
        regressor=Pipeline([("on", on_isleme), ("model", LinearRegression())]),
        func=np.log, inverse_func=np.exp,
    )
    adaylar["Ridge + log hedef"] = TransformedTargetRegressor(
        regressor=Pipeline([("on", on_isleme), ("model", Ridge(**PARAMETRELER["ridge"]))]),
        func=np.log, inverse_func=np.exp,
    )
    adaylar["Log girdi + Ridge + log hedef"] = TransformedTargetRegressor(
        regressor=Pipeline([("on", on_isleme_log), ("model", Ridge(**PARAMETRELER["log_ridge"]))]),
        func=np.log, inverse_func=np.exp,
    )
    adaylar["Gradient Boosting + log hedef"] = TransformedTargetRegressor(
        regressor=Pipeline([("on", on_isleme), ("model", GradientBoostingRegressor(**PARAMETRELER["gradient_boosting"], random_state=0))]),
        func=np.log, inverse_func=np.exp,
    )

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

on_isleme_bilgi = "OneHotEncoder + log1p + StandardScaler" if "Log girdi" in secilen else "OneHotEncoder + StandardScaler"
model_kaydet(
    MODUL, model, X, y, cv=sonuclar[secilen], taban=taban,
    algoritma=secilen,
    parametreler={
        "on_isleme": on_isleme_bilgi,
        "hedef_donusumu": "log" if "log hedef" in secilen else "yok",
        "cv": "KFold(5, shuffle=True, random_state=42)",
        **PARAMETRELER,
    },
    sinirlar=[
        "Eğitim verisi 400 yapay proje içerir; gerçek piyasa koşulları, enflasyon ve özel mimari tasarımlar maliyeti değiştirebilir.",
        "Eğitim aralığının dışındaki çok büyük/küçük alan veya kat sayılarında tahmin güvenilirliği azalır.",
        "Proje süresi, müteahhit deneyimi ve malzeme kalitesi gibi tabloda yer almayan etkenler modele dahil değildir.",
    ],
)
