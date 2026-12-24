# -*- coding: utf-8 -*-
"""
HASAR MODÜLÜ — Bina Hasar Seviyesi Tahmini.

Çalıştırma (depo klasöründen):   python modules/hasar/train.py
Üretir:  modules/hasar/model/model.joblib  ve  modules/hasar/model/meta.json
Test:    python tools/test_modul.py hasar
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from sklearn.compose import ColumnTransformer
from sklearn.ensemble import GradientBoostingClassifier, RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from core.yardimci import cv_olc, model_kaydet, taban_olc, veri_yukle

# ============================================================================
# PARAMETRELER — değiştirilebilir tüm ayarlar burada toplanmıştır.
# ============================================================================
PARAMETRELER = {
    "lojistik": {"C": 5.0, "class_weight": None, "max_iter": 1000},
    "rastgele_orman": {
        "n_estimators": 300,
        "criterion": "entropy",
        "max_depth": 10,
        "min_samples_leaf": 2,
        "max_features": "sqrt",
        "class_weight": "balanced",
    },
    "gradient_boosting": {"n_estimators": 150, "learning_rate": 0.05, "max_depth": 2, "subsample": 0.8, "min_samples_leaf": 5},
}

MODUL = "hasar"
X, y, gruplar = veri_yukle(MODUL)

# 1) Ön işleme: kategorik sütunlar için OneHotEncoder, sayısal sütunlar için StandardScaler.
kategori = X.select_dtypes(exclude="number").columns.tolist()
sayi = X.select_dtypes(include="number").columns.tolist()
on_isleme = ColumnTransformer([
    ("kategori", OneHotEncoder(handle_unknown="ignore"), kategori),
    ("sayi", StandardScaler(), sayi),
])

# 2) Aday modeller
adaylar = {
    "Lojistik regresyon": Pipeline([("on", on_isleme), ("model", LogisticRegression(**PARAMETRELER["lojistik"], random_state=0))]),
    "Rastgele orman": Pipeline([("on", on_isleme), ("model", RandomForestClassifier(**PARAMETRELER["rastgele_orman"], random_state=0))]),
    "Gradient Boosting": Pipeline([("on", on_isleme), ("model", GradientBoostingClassifier(**PARAMETRELER["gradient_boosting"], random_state=0))]),
}

print("--- Taban ---")
taban = taban_olc(MODUL, X, y, gruplar)
sonuclar = {}
for ad, model in adaylar.items():
    print(f"--- {ad} ---")
    sonuclar[ad] = cv_olc(MODUL, model, X, y, gruplar)

# 3) En iyi CV doğruluğuna (accuracy) sahip adayı seç, TÜM veriyle eğit ve kaydet.
secilen = max(sonuclar, key=lambda a: sonuclar[a]["accuracy"])
print(f"\nSeçilen model: {secilen} (CV accuracy = {sonuclar[secilen]['accuracy']:.4f})")
model = adaylar[secilen].fit(X, y)

model_kaydet(
    MODUL, model, X, y, cv=sonuclar[secilen], taban=taban,
    algoritma=secilen,
    parametreler={
        "on_isleme": "OneHotEncoder + StandardScaler",
        "cv": "StratifiedKFold(5, shuffle=True, random_state=42)",
        **PARAMETRELER,
    },
    sinirlar=[
        "Eğitim verisi 400 yapay bina içerir; komşu hasar sınıfları (ör. Orta ile Ağır) arasındaki sınırda yanılma olasılığı daha yüksektir.",
        "Yüksek hasar sınıflarında (Ağır/Yıkık) örnek sayısı azsa model bu sınıfları bir alt sınıfa kaydırabilir.",
        "Yalnızca tabloda yer alan değerlere bakar; taşıyıcı sistem düzensizlikleri, malzeme kalitesi ve zemin-yapı etkileşimi modelde yoktur.",
    ],
)
