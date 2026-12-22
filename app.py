# -*- coding: utf-8 -*-
"""Ana sayfa: modüllerin durumunu gösterir. Modül sayfaları 'pages' klasöründedir."""
import pandas as pd
import streamlit as st

from core.arac import meta_oku, model_hazir_mi
from core.moduller import MODULLER

st.set_page_config(
    page_title="İnşaat Yapay Zekâ Aracı",
    page_icon="🏗️",
    layout="wide",
)

# Hafif ve güvenli görsel iyileştirmeler (core/ ve pages/ sözleşmesine dokunulmaz)
st.markdown(
    """
    <style>
    .hero-box {
        background: linear-gradient(135deg, #0F172A 0%, #1E3A8A 65%, #2563EB 100%);
        padding: 1.8rem 2rem;
        border-radius: 14px;
        color: #FFFFFF;
        margin-bottom: 1.5rem;
        box-shadow: 0 6px 20px rgba(15, 23, 42, 0.12);
    }
    .hero-box h1 {
        margin: 0 0 0.4rem 0;
        font-size: 2rem;
        font-weight: 700;
        color: #FFFFFF;
    }
    .hero-box p {
        margin: 0;
        font-size: 1rem;
        color: #E2E8F0;
    }
    .mod-card {
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 12px;
        padding: 1rem 1.15rem;
        margin-bottom: 0.9rem;
        box-shadow: 0 2px 8px rgba(15, 23, 42, 0.04);
    }
    .mod-title {
        font-weight: 700;
        font-size: 1.05rem;
        color: #0F172A;
        margin-bottom: 0.25rem;
    }
    .mod-meta {
        font-size: 0.88rem;
        color: #475569;
        margin-bottom: 0.35rem;
    }
    .mod-badge {
        display: inline-block;
        padding: 0.15rem 0.55rem;
        border-radius: 999px;
        font-size: 0.78rem;
        font-weight: 600;
        background: #DBEAFE;
        color: #1E40AF;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    """
    <div class="hero-box">
        <h1>🏗️ İnşaat Mühendisliğinde Yapay Zekâ Aracı</h1>
        <p>Yedi tahmin modülü tek çatı altında · Öğrenci No: 2022232055 · Soldaki menüden bir modül seçerek tahmin yapabilirsiniz.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

satirlar, hazir = [], 0
reg_r2, cls_acc = [], []
kartlar = []

for ad, m in sorted(MODULLER.items(), key=lambda kv: kv[1]["sira"]):
    if model_hazir_mi(ad):
        hazir += 1
        meta = meta_oku(ad)
        sonuc = meta["cv"].get(m["olcut"])
        algoritma = meta.get("algoritma", "-")
        n_egitim = meta.get("n_egitim", "-")
        durum = "✅ Hazır"
        basari = f"{m['olcut']} = {sonuc:.3f}" if sonuc is not None else ""
        if m["gorev"] == "regresyon" and sonuc is not None:
            reg_r2.append(sonuc)
        elif m["gorev"] == "siniflandirma" and sonuc is not None:
            cls_acc.append(sonuc)
    else:
        algoritma, n_egitim = "-", "-"
        durum, basari = "⏳ Henüz eklenmedi", ""

    gorev_etiket = "Regresyon" if m["gorev"] == "regresyon" else "Sınıflandırma"
    satirlar.append({
        "#": m["sira"],
        "Modül": m["baslik"],
        "Görev": gorev_etiket,
        "Algoritma": algoritma,
        "Eğitim Satırı": n_egitim,
        "Çapraz Doğrulama": basari,
        "Durum": durum,
    })
    kartlar.append((m, gorev_etiket, algoritma, basari, durum))

# Üst KPI metrikleri
c1, c2, c3, c4 = st.columns(4)
c1.metric("Hazır Modül", f"{hazir} / {len(MODULLER)}")
c2.metric("Öğrenci Modülleri", f"{max(0, hazir - 1)} / {len(MODULLER) - 1}", "Enerji örnek")
c3.metric("Ort. Regresyon R²", f"{(sum(reg_r2) / len(reg_r2)):.3f}" if reg_r2 else "-")
c4.metric("Ort. Sınıflandırma Doğruluğu", f"{(sum(cls_acc) / len(cls_acc)):.3f}" if cls_acc else "-")

st.subheader("Modül Özeti")
st.dataframe(pd.DataFrame(satirlar), hide_index=True, use_container_width=True)

st.subheader("Modül Kartları")
cols = st.columns(2)
for i, (m, gorev_etiket, algoritma, basari, durum) in enumerate(kartlar):
    with cols[i % 2]:
        st.markdown(
            f"""
            <div class="mod-card">
                <div class="mod-title">{m['sira']}. {m['baslik']}</div>
                <div class="mod-meta">{m['ozet']}</div>
                <span class="mod-badge">{gorev_etiket}</span>
                <span class="mod-badge">{algoritma}</span>
                <span class="mod-badge">{basari or durum}</span>
            </div>
            """,
            unsafe_allow_html=True,
        )

st.info(
    "ℹ️ Bu araç eğitim amaçlıdır. Tahminler yapay (simüle) verilerle eğitilmiş modellerden gelir; "
    "gerçek bir mühendislik kararında kullanılamaz."
)
