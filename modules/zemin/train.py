# -*- coding: utf-8 -*-
"""
ZEMİN MODÜLÜ — Sıvılaşma Riski Tahmini.

Çalıştırma (depo klasöründen):   python modules/zemin/train.py
Üretir:  modules/zemin/model/model.joblib  ve  modules/zemin/model/meta.json
Test:    python tools/test_modul.py zemin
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
    "lojistik": {"C": 1.0, "class_weight": None, "max_iter": 1000},
    "lojistik_dengeli": {"C": 1.0, "class_weight": "balanced", "max_iter": 1000},
    "rastgele_orman": {"n_estimators": 250, "max_depth": 8, "min_samples_leaf": 2, "max_features": "sqrt", "class_weight": None},
    "rastgele_orman_dengeli": {"n_estimators": 250, "max_depth": 8, "min_samples_leaf": 2, "max_features": "sqrt", "class_weight": "balanced"},
    "gradient_boosting": {"n_estimators": 150, "learning_rate": 0.05, "max_depth": 3, "subsample": 0.8},
}

MODUL = "zemin"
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
    "Lojistik regresyon (dengeli)": Pipeline([("on", on_isleme), ("model", LogisticRegression(**PARAMETRELER["lojistik_dengeli"], random_state=0))]),
    "Rastgele orman": Pipeline([("on", on_isleme), ("model", RandomForestClassifier(**PARAMETRELER["rastgele_orman"], random_state=0))]),
    "Rastgele orman (dengeli)": Pipeline([("on", on_isleme), ("model", RandomForestClassifier(**PARAMETRELER["rastgele_orman_dengeli"], random_state=0))]),
    "Gradient Boosting": Pipeline([("on", on_isleme), ("model", GradientBoostingClassifier(**PARAMETRELER["gradient_boosting"], random_state=0))]),
}

print("--- Taban ---")
taban = taban_olc(MODUL, X, y, gruplar)
sonuclar = {}
for ad, model in adaylar.items():
    print(f"--- {ad} ---")
    sonuclar[ad] = cv_olc(MODUL, model, X, y, gruplar)

# 3) Hem doğruluk (accuracy) hem pozitif sınıf duyarlılığı (recall_pozitif) yüksek olan adayı seç.
#    Öncelik: recall_pozitif >= 0.75 şartını sağlayanlar arasından en yüksek accuracy.
uygun = [a for a, s in sonuclar.items() if s["recall_pozitif"] >= 0.75]
secilen = max(uygun or list(sonuclar), key=lambda a: (sonuclar[a]["accuracy"], sonuclar[a]["recall_pozitif"]))
print(f"\nSeçilen model: {secilen} (accuracy = {sonuclar[secilen]['accuracy']:.4f}, recall = {sonuclar[secilen]['recall_pozitif']:.4f})")
model = adaylar[secilen].fit(X, y)

model_kaydet(
    MODUL, model, X, y, cv=sonuclar[secilen], taban=taban,
    algoritma=secilen,
    parametreler={
        "on_isleme": "OneHotEncoder + StandardScaler",
        "cv": "GroupKFold(5) - sondaj_no",
        **PARAMETRELER,
    },
    sinirlar=[
        "Model yalnızca YASS altındaki kumlu tabakalardan oluşan yapay SPT verileriyle eğitilmiştir; kil, çakıl veya YASS üstü tabakalarda kullanılamaz.",
        "Sismik büyüklük (Mw) veya ince dane plastisitesi gibi tabloda yer almayan geoteknik etkiler modele dahil değildir.",
        "Sınır değerlere (FS ≈ 1.0) yakın tabakalarda yanlış alarm veya sıvılaşma riskini kaçırma olasılığı devam eder.",
    ],
)
