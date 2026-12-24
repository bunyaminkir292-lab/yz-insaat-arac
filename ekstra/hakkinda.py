# -*- coding: utf-8 -*-
"""Proje Hakkında ve sözleşme uyumu sayfası."""
import json
import platform
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import sklearn
import streamlit as st

from ekstra.tema import logo_base64

KOK = Path(__file__).resolve().parents[1]


def sayfa():
    st.set_page_config(page_title="Proje Hakkında", page_icon="ℹ️", layout="wide")

    cu_b64 = logo_base64("cu_logo.png")
    imb_b64 = logo_base64("imb_logo.jpg")
    cu_img = f'<img src="{cu_b64}" alt="ÇÜ Logo"/>' if cu_b64 else "ÇÜ"
    imb_img = f'<img src="{imb_b64}" alt="İMB Logo"/>' if imb_b64 else "İMB"

    st.markdown(
        f"""
        <div class="hero-box">
            <div class="hero-logo-wrap">{cu_img}</div>
            <div class="hero-center">
                <div class="hero-kicker">Proje Bilgileri ve Teknik Mimari</div>
                <div class="hero-title">Proje Hakkında</div>
                <div class="hero-sub">
                    Bünyamin Kır (2022232055) · Danışman: Prof. Dr. A. Kamil TANRIKULU · Aralık 2026
                </div>
            </div>
            <div class="hero-logo-wrap">{imb_img}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    col1, col2 = st.columns(2)
    with col1:
        st.subheader("Proje Bağlantıları")
        st.markdown(
            """
            - **GitHub Deposu:** [github.com/bunyaminkir292-lab/yz-insaat-arac](https://github.com/bunyaminkir292-lab/yz-insaat-arac)
            - **Streamlit Uygulaması:** [hasar-tahmin-araci-ghphn9wlipttehar4fmz69.streamlit.app](https://hasar-tahmin-araci-ghphn9wlipttehar4fmz69.streamlit.app/)
            - **Öğrenci Kimlik Dosyası:** `ogrenci_kimligi.json` (`paket_no: 2022232055`)
            - **Doğrulama Durumu:** `python tools/test_modul.py --hepsi` → **7 / 7 KONTROLLÜ (0 HATA)**
            """
        )

        st.subheader("Klasör ve Sözleşme Uyumu")
        st.markdown(
            """
            - `core/` ve `pages/` klasörlerine **hiç dokunulmamıştır**; SHA-256 özetleri orijinalleriyle birebir aynıdır.
            - Tüm veri dosyaları (`VeriPaketi_2022232055` ve `BetonPaketi_2022232055`) değiştirilmeden kullanılmıştır.
            - Her `model.joblib`, ham girdi DataFrame'ini doğrudan alan tek bir standart `scikit-learn` `Pipeline` nesnesidir.
            - Gelişmiş arayüz ve analiz sayfaları tamamen ayrı `ekstra/` klasöründe tutulmaktadır.
            """
        )

    with col2:
        st.subheader("Çalışma Ortamı Sürümleri")
        ortam_df = pd.DataFrame([
            {"Bileşen": "Python", "Sürüm": platform.python_version()},
            {"Bileşen": "scikit-learn", "Sürüm": sklearn.__version__},
            {"Bileşen": "pandas", "Sürüm": pd.__version__},
            {"Bileşen": "numpy", "Sürüm": np.__version__},
            {"Bileşen": "joblib", "Sürüm": joblib.__version__},
            {"Bileşen": "streamlit", "Sürüm": st.__version__},
        ])
        st.dataframe(ortam_df, hide_index=True, use_container_width=True)

        kimlik_yolu = KOK / "ogrenci_kimligi.json"
        if kimlik_yolu.exists():
            kimlik = json.loads(kimlik_yolu.read_text(encoding="utf-8"))
            st.subheader("Veri Paketi SHA-256 Özeti")
            ozet_df = pd.DataFrame([
                {"Modül": k, "SHA-256 (ilk 16 karakter)": v[:16] + "…"}
                for k, v in kimlik.get("veri_ozeti", {}).items()
            ])
            st.dataframe(ozet_df, hide_index=True, use_container_width=True)

    st.warning(
        "⚠️ **Önemli Uyarı:** Bu uygulamadaki tüm veriler eğitim amacıyla üretilmiş yapay (simüle) verilerdir. "
        "Araç yalnızca karar destek ve öğrenme amaçlıdır; gerçek bir mühendislik tasarımı ya da saha kararı için kullanılamaz."
    )


sayfa()
