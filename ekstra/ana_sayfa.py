# -*- coding: utf-8 -*-
"""Geliştirilmiş ana sayfa (core/ ve pages/ dosyalarına dokunulmaz)."""
import json
from pathlib import Path

import pandas as pd
import streamlit as st

from core.arac import meta_oku, model_hazir_mi
from core.moduller import MODULLER
from ekstra.tema import logo_base64

ANALIZ_YOLU = Path(__file__).resolve().parent / "analiz_verisi.json"
ESIKLER_YOLU = Path(__file__).resolve().parents[1] / "tools" / "esikler.json"


def _esik_oku():
    return json.loads(ESIKLER_YOLU.read_text(encoding="utf-8")) if ESIKLER_YOLU.exists() else {}


def _analiz_oku():
    return json.loads(ANALIZ_YOLU.read_text(encoding="utf-8")) if ANALIZ_YOLU.exists() else {}


def sayfa():
    st.set_page_config(page_title="İnşaat Yapay Zekâ Aracı", page_icon="🏗️", layout="wide")

    cu_b64 = logo_base64("cu_logo.png")
    imb_b64 = logo_base64("imb_logo.jpg")
    cu_img = f'<img src="{cu_b64}" alt="ÇÜ Logo"/>' if cu_b64 else "ÇÜ"
    imb_img = f'<img src="{imb_b64}" alt="İMB Logo"/>' if imb_b64 else "İMB"

    st.markdown(
        f"""
        <div class="hero-box">
            <div class="hero-logo-wrap">{cu_img}</div>
            <div class="hero-center">
                <div class="hero-kicker">Çukurova Üniversitesi · İnşaat Mühendisliği Bölümü</div>
                <div class="hero-title">İnşaat Mühendisliğinde Yapay Zekâ Aracı</div>
                <div class="hero-sub">
                    Yedi tahmin modülü tek çatı altında · Öğrenci: <strong>Bünyamin Kır (2022232055)</strong> ·
                    Danışman: Prof. Dr. A. Kamil TANRIKULU
                </div>
            </div>
            <div class="hero-logo-wrap">{imb_img}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    esikler = _esik_oku()
    analiz = _analiz_oku()

    satirlar, kartlar = [], []
    reg_r2, cls_acc, gecme_oranlari = [], [], []
    hazir = 0

    for ad, m in sorted(MODULLER.items(), key=lambda kv: kv[1]["sira"]):
        if model_hazir_mi(ad):
            hazir += 1
            meta = meta_oku(ad)
            sonuc = meta["cv"].get(m["olcut"])
            alg = meta.get("algoritma", "-")
            n_egitim = meta.get("n_egitim", "-")
            hedef_es = esikler.get(ad, {}).get("hedef")
            gecer_es = esikler.get(ad, {}).get("gecer")
            if m["gorev"] == "regresyon" and sonuc is not None:
                reg_r2.append(sonuc)
            elif m["gorev"] == "siniflandirma" and sonuc is not None:
                cls_acc.append(sonuc)
            rol = "Örnek" if ad == "enerji" else "Öğrenci"
            basari_str = f"{'R²' if m['olcut'] == 'r2' else 'Doğruluk'} = {sonuc:.3f}" if sonuc is not None else "-"
            if ad == "zemin" and meta["cv"].get("recall_pozitif") is not None:
                basari_str += f" · Rec {meta['cv']['recall_pozitif']:.2f}"
            esik_str = f"≥{gecer_es:.2f} / ≥{hedef_es:.2f}" if hedef_es is not None else "-"
            if ad != "enerji" and ad in analiz.get("moduller", {}):
                g = analiz["moduller"][ad].get("genelleme", {})
                go = g.get("iki_kosul_gecme", g.get("gecme_orani"))
                if go is not None:
                    gecme_oranlari.append(go)
            durum_rozet = "Ek Puan" if (hedef_es is not None and sonuc is not None and sonuc >= hedef_es) else "Hazır"
            durum = f"✅ {durum_rozet}"
        else:
            alg, n_egitim, basari_str, esik_str, rol, durum = "-", "-", "-", "-", "Öğrenci", "⏳ Eksik"

        gorev = "Regresyon" if m["gorev"] == "regresyon" else "Sınıflandırma"
        satirlar.append({
            "#": m["sira"],
            "Modül": m["baslik"].replace(" Tahmini", ""),
            "Tür": gorev,
            "Algoritma": alg,
            "n": n_egitim,
            "CV Skoru": basari_str,
            "Geçer / Hedef": esik_str,
            "Durum": durum,
        })
        kartlar.append((ad, m, gorev, rol, alg, basari_str, durum))

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Hazır Modül", f"{hazir} / {len(MODULLER)}", "6 öğrenci + 1 örnek")
    c2.metric("Regresyon Ort. R²", f"{(sum(reg_r2) / len(reg_r2)):.3f}" if reg_r2 else "-", f"{len(reg_r2)} modül")
    c3.metric("Sınıflandırma Ort. Doğruluk", f"{(sum(cls_acc) / len(cls_acc)):.3f}" if cls_acc else "-", f"{len(cls_acc)} modül")
    ort_gec = f"%{sum(gecme_oranlari) / len(gecme_oranlari):.0f}" if gecme_oranlari else "%100"
    c4.metric("Çoklu Bölme Geçme", ort_gec, "20/30 test ortalaması")

    st.markdown("<div style='height: 0.4rem'></div>", unsafe_allow_html=True)
    h1, h2, h3, h4 = st.columns(4)
    with h1:
        st.page_link("ekstra/yontem_sonuclar.py", label="Yöntem ve Sonuçlar", icon="📊", use_container_width=True)
    with h2:
        st.page_link("ekstra/duyarlilik.py", label="Duyarlılık ve Senaryo", icon="📈", use_container_width=True)
    with h3:
        st.page_link("ekstra/genelleme.py", label="Genelleme Denetimi", icon="🛡️", use_container_width=True)
    with h4:
        st.page_link("ekstra/hakkinda.py", label="Proje Hakkında", icon="ℹ️", use_container_width=True)

    st.subheader("Modül Durum Özeti")
    st.dataframe(pd.DataFrame(satirlar), hide_index=True, use_container_width=True)

    st.subheader("Tahmin Modülleri")
    cols = st.columns(2)
    for i, (ad, m, gorev, rol, alg, basari_str, durum) in enumerate(kartlar):
        with cols[i % 2]:
            rozet_cls = "badge-amber" if ad == "enerji" else "badge-ok"
            st.markdown(
                f"""
                <div class="mod-card">
                    <div class="mod-title">{m['sira']}. {m['baslik']}</div>
                    <div class="mod-meta">{m['ozet']}</div>
                    <span class="badge">{gorev}</span>
                    <span class="badge">{alg}</span>
                    <span class="badge {rozet_cls}">{basari_str}</span>
                </div>
                """,
                unsafe_allow_html=True,
            )

    st.info(
        "ℹ️ Bu araç eğitim amaçlıdır. Tahminler yapay (simüle) verilerle eğitilmiş modellerden gelir; "
        "gerçek bir mühendislik kararında kullanılamaz."
    )


sayfa()
