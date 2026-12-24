# -*- coding: utf-8 -*-
"""Yöntem ve Sonuçlar sayfası — aday model karşılaştırmaları ve eşikler."""
import json
from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st

from core.moduller import MODULLER
from ekstra.tema import tema_renkleri

ANALIZ_YOLU = Path(__file__).resolve().parent / "analiz_verisi.json"


def _analiz_oku():
    return json.loads(ANALIZ_YOLU.read_text(encoding="utf-8"))


def sayfa():
    st.set_page_config(page_title="Yöntem ve Sonuçlar", page_icon="📊", layout="wide")
    r = tema_renkleri()
    veri = _analiz_oku()
    moduller = veri["moduller"]

    st.title("📊 Yöntem ve Sonuçlar")
    st.caption(
        "Her modülde aynı çapraz doğrulama düzeniyle denenen aday modellerin taban model ve "
        "geçme/ek puan eşikleriyle karşılaştırması. Değerler eğitim verisindeki 5 katlı çapraz doğrulamadan gelir."
    )

    # --- 1) Tüm modüllerin genel bakışı ---
    st.subheader("1. Altı Öğrenci Modülüne Genel Bakış")
    KISA_AD = {
        "maliyet": "Maliyet",
        "sure": "Yapım Süresi",
        "sehim": "Kiriş Sehimi",
        "hasar": "Bina Hasarı",
        "zemin": "Sıvılaşma",
        "beton": "Beton",
    }
    genel_satirlar = []
    for ad in ["maliyet", "sure", "sehim", "hasar", "zemin", "beton"]:
        md = moduller[ad]
        olcut = md["esikler"]["olcut"]
        sec = md["secilen"]["metrikler"][olcut]
        tab = md["taban"][olcut]
        genel_satirlar.append({
            "Modül": KISA_AD[ad],
            "Ölçüt": "R²" if olcut == "r2" else "Doğruluk",
            "Seçilen": round(sec, 4),
            "Taban": round(tab, 4),
            "Geçme": md["esikler"]["gecer"],
            "Ek Puan Hedefi": md["esikler"]["hedef"],
        })
    df_genel = pd.DataFrame(genel_satirlar)
    katman_bar = (
        alt.Chart(df_genel)
        .mark_bar(cornerRadiusTopLeft=5, cornerRadiusTopRight=5, size=44)
        .encode(
            x=alt.X("Modül:N", sort=None, title=None, axis=alt.Axis(labelAngle=0, labelOverlap=False, labelLimit=140)),
            y=alt.Y("Seçilen:Q", scale=alt.Scale(domain=[0, 1.05]), title="Çapraz Doğrulama Skoru (R² / Doğruluk)"),
            color=alt.Color("Ölçüt:N", scale=alt.Scale(range=["#00693E", "#2563EB"])),
            tooltip=["Modül", "Ölçüt", "Seçilen", "Taban", "Geçme", "Ek Puan Hedefi"],
        )
    )
    katman_hedef = (
        alt.Chart(df_genel)
        .mark_tick(color="#D97706", thickness=3, size=42)
        .encode(x=alt.X("Modül:N", sort=None), y="Ek Puan Hedefi:Q")
    )
    katman_gecer = (
        alt.Chart(df_genel)
        .mark_tick(color="#DC2626", thickness=2, size=42)
        .encode(x=alt.X("Modül:N", sort=None), y="Geçme:Q")
    )
    katman_yazi = (
        alt.Chart(df_genel)
        .mark_text(dy=-10, fontWeight="bold", color=r["chart_text"])
        .encode(x=alt.X("Modül:N", sort=None), y="Seçilen:Q", text=alt.Text("Seçilen:Q", format=".3f"))
    )
    chart_genel = (
        (katman_bar + katman_gecer + katman_hedef + katman_yazi)
        .properties(height=280, background=r["chart_bg"])
        .configure_axis(labelColor=r["chart_text"], titleColor=r["chart_text"], gridColor=r["chart_grid"])
        .configure_legend(labelColor=r["chart_text"], titleColor=r["chart_text"], orient="top")
        .configure_view(stroke=r["chart_grid"])
    )
    st.altair_chart(chart_genel, use_container_width=True)
    st.caption("Kırmızı çizgi: Geçme eşiği · Turuncu çizgi: Ek puan hedefi · Çubuk: Seçilen modelin 5 katlı CV skoru.")

    # --- 2) Modül ayrıntısı ---
    st.subheader("2. Modül Ayrıntısı: Adaylar Nasıl Karşılaştırıldı?")
    secenekler = ["maliyet", "sure", "sehim", "hasar", "zemin", "beton"]
    qp_modul = st.query_params.get("modul")
    varsayilan_idx = secenekler.index(qp_modul) if qp_modul in secenekler else 0
    secili_ad = st.selectbox(
        "Modül seçin",
        secenekler,
        index=varsayilan_idx,
        format_func=lambda a: MODULLER[a]["baslik"],
    )
    md = moduller[secili_ad]
    es = md["esikler"]
    olcut = es["olcut"]
    olcut_ad = "R²" if olcut == "r2" else "Doğruluk"

    aday_satirlari = [
        {"Model": "Taban (öğrenmeyen)", "Rol": "Taban", "Skor": md["taban"][olcut], **md["taban"]}
    ]
    for a in md["adaylar"]:
        rol = "Seçilen" if a["ad"] == md["secilen"]["ad"] else "Diğer aday"
        aday_satirlari.append({"Model": a["ad"], "Rol": rol, "Skor": a["metrikler"][olcut], **a["metrikler"]})
    df_aday = pd.DataFrame(aday_satirlari)

    col_sol, col_sag = st.columns([1.65, 1.0])
    with col_sol:
        min_x = min(0.0, float(df_aday["Skor"].min()) - 0.05)
        bars = (
            alt.Chart(df_aday)
            .mark_bar(cornerRadiusEnd=5, size=24)
            .encode(
                y=alt.Y("Model:N", sort=alt.EncodingSortField("Skor", order="descending"), title=None, axis=alt.Axis(labelLimit=240, labelOverlap=False)),
                x=alt.X("Skor:Q", scale=alt.Scale(domain=[min_x, 1.04]), title=f"5 Katlı Çapraz Doğrulama ({olcut_ad})"),
                color=alt.Color(
                    "Rol:N",
                    scale=alt.Scale(
                        domain=["Seçilen", "Diğer aday", "Taban"],
                        range=["#00693E", "#64748B", "#CBD5E1"],
                    ),
                ),
                tooltip=["Model", "Rol", alt.Tooltip("Skor:Q", format=".4f")],
            )
        )
        labels = (
            alt.Chart(df_aday)
            .mark_text(align="left", dx=5, color=r["chart_text"], fontWeight="bold")
            .encode(
                y=alt.Y("Model:N", sort=alt.EncodingSortField("Skor", order="descending")),
                x="Skor:Q",
                text=alt.Text("Skor:Q", format=".3f"),
            )
        )
        esik_df = pd.DataFrame([
            {"deger": es["gecer"], "tur": f"Geçme ({es['gecer']:.2f})"},
            {"deger": es["hedef"], "tur": f"Ek puan ({es['hedef']:.2f})"},
        ])
        rules = (
            alt.Chart(esik_df)
            .mark_rule(strokeDash=[5, 4], strokeWidth=2)
            .encode(
                x="deger:Q",
                color=alt.Color("tur:N", scale=alt.Scale(range=["#DC2626", "#D97706"]), title="Eşikler"),
            )
        )
        ch = (
            (bars + labels + rules)
            .properties(height=max(260, len(df_aday) * 44), background=r["chart_bg"])
            .configure_axis(labelColor=r["chart_text"], titleColor=r["chart_text"], gridColor=r["chart_grid"])
            .configure_legend(labelColor=r["chart_text"], titleColor=r["chart_text"], orient="bottom")
            .configure_view(stroke=r["chart_grid"])
        )
        st.altair_chart(ch, use_container_width=True)

    with col_sag:
        sec_met = md["secilen"]["metrikler"]
        sec_skor = sec_met[olcut]
        tab_skor = md["taban"][olcut]
        st.metric(
            f"Seçilen {olcut_ad}",
            f"{sec_skor:.4f}",
            f"+{sec_skor - tab_skor:.3f} tabana göre",
        )
        if olcut == "r2":
            mae_sec = sec_met["mae"]
            mae_tab = md["taban"]["mae"]
            birim = MODULLER[secili_ad]["birim"]
            gosterim = MODULLER[secili_ad]["gosterim"]
            st.metric(
                f"Ortalama Mutlak Hata ({gosterim['birim']})",
                f"{mae_sec / gosterim['carpan']:.2f} {gosterim['birim']}",
                f"-{(mae_tab - mae_sec) / gosterim['carpan']:.2f} {gosterim['birim']}",
                delta_color="inverse",
            )
        elif "recall_pozitif" in sec_met:
            st.metric(
                "Sıvılaşan Sınıf Duyarlılığı (Recall)",
                f"{sec_met['recall_pozitif']:.3f}",
                f"Hedef ≥ {es['ek_kosullar']['recall_pozitif']['hedef']:.2f}",
            )
        elif "bir_sinif_dogrulugu" in sec_met:
            st.metric(
                "En Fazla 1 Sınıf Hatayla Doğruluk",
                f"{sec_met['bir_sinif_dogrulugu']:.3f}",
                f"+{sec_met['bir_sinif_dogrulugu'] - md['taban']['bir_sinif_dogrulugu']:.3f} tabana göre",
            )

        st.markdown(
            f"""
            <div class="info-panel">
                <strong>Neden bu model?</strong><br/>
                {md['neden']}
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.dataframe(
        df_aday.drop(columns=["Skor"]).round(4),
        hide_index=True,
        use_container_width=True,
    )


sayfa()
