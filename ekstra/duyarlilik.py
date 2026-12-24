# -*- coding: utf-8 -*-
"""Duyarlılık Eğrisi ve İki Senaryo Karşılaştırma sayfası."""
import numpy as np
import altair as alt
import pandas as pd
import streamlit as st

from core.arac import meta_oku, model_hazir_mi
from core.moduller import MODULLER
from core.arac import _yukle
from core.moduller import model_yolu
from ekstra.tema import tema_renkleri


def _tahmin_etiketi(ad, m, meta, deger):
    if meta["gorev"] == "regresyon":
        g = m["gosterim"]
        return f"{deger / g['carpan']:,.{g['ondalik']}f}".replace(",", " ") + f" {g['birim']}"
    return meta["siniflar"][str(int(round(deger)))]


def _varsayilan_satir(meta):
    satir = {}
    for g in meta["girdiler"]:
        if g["tip"] == "kategori":
            satir[g["ad"]] = g.get("varsayilan", g["secenekler"][0])
        else:
            satir[g["ad"]] = int(g["medyan"]) if g.get("tamsayi") else float(g["medyan"])
    return satir


def sayfa():
    st.set_page_config(page_title="Duyarlılık ve Senaryo Analizi", page_icon="📈", layout="wide")
    r = tema_renkleri()

    st.title("📈 Duyarlılık ve Senaryo Analizi")
    st.caption(
        "Bir girdiyi eğitim aralığı boyunca değiştirip diğerlerini sabit tutarak modelin fiziksel olarak "
        "mantıklı davranıp davranmadığını inceleyin; ya da iki farklı tasarım senaryosunu yan yana karşılaştırın."
    )

    hazir_moduller = [
        ad for ad, _ in sorted(MODULLER.items(), key=lambda kv: kv[1]["sira"]) if model_hazir_mi(ad)
    ]
    qp_modul = st.query_params.get("modul")
    m_idx = hazir_moduller.index(qp_modul) if qp_modul in hazir_moduller else hazir_moduller.index("beton") if "beton" in hazir_moduller else 0

    secili = st.selectbox(
        "Modül",
        hazir_moduller,
        index=m_idx,
        format_func=lambda a: MODULLER[a]["baslik"],
    )
    m = MODULLER[secili]
    model, meta = _yukle(secili, model_yolu(secili).stat().st_mtime)
    girdiler = meta["girdiler"]
    sayisal_girdiler = [g["ad"] for g in girdiler if g["tip"] == "sayi"]
    kat_girdiler = [g["ad"] for g in girdiler if g["tip"] == "kategori"]

    tab1, tab2 = st.tabs(["Tek Değişkenli Duyarlılık Eğrisi", "Senaryo Karşılaştırma (A vs B)"])

    with tab1:
        c_g1, c_g2 = st.columns([1.2, 1.0])
        qp_girdi = st.query_params.get("girdi")
        g_idx = sayisal_girdiler.index(qp_girdi) if qp_girdi in sayisal_girdiler else 0
        with c_g1:
            secili_girdi = st.selectbox("Değiştirilecek sayısal girdi", sayisal_girdiler, index=g_idx)
        with c_g2:
            if kat_girdiler:
                kirilim = st.selectbox(
                    "Kategorik kırılım (isteğe bağlı)",
                    ["Yok"] + kat_girdiler,
                    index=0,
                )
            else:
                kirilim = "Yok"

        taban_satir = _varsayilan_satir(meta)
        with st.expander("Diğer girdilerin sabit değerleri"):
            cols = st.columns(2)
            for i, g in enumerate(girdiler):
                if g["ad"] == secili_girdi or g["ad"] == kirilim:
                    continue
                with cols[i % 2]:
                    if g["tip"] == "kategori":
                        taban_satir[g["ad"]] = st.selectbox(
                            g["ad"],
                            g["secenekler"],
                            index=g["secenekler"].index(taban_satir[g["ad"]]),
                            key=f"duy_{secili}_{g['ad']}",
                        )
                    elif g.get("tamsayi"):
                        taban_satir[g["ad"]] = int(
                            st.number_input(
                                g["ad"],
                                value=int(taban_satir[g["ad"]]),
                                step=1,
                                key=f"duy_{secili}_{g['ad']}",
                            )
                        )
                    else:
                        adim = max((g["max"] - g["min"]) / 50, 1e-4)
                        taban_satir[g["ad"]] = float(
                            st.number_input(
                                g["ad"],
                                value=float(taban_satir[g["ad"]]),
                                step=float(f"{adim:.2g}"),
                                key=f"duy_{secili}_{g['ad']}",
                            )
                        )

        g_meta = next(g for g in girdiler if g["ad"] == secili_girdi)
        xs = np.linspace(g_meta["min"], g_meta["max"], 60)
        if g_meta.get("tamsayi"):
            xs = np.unique(np.round(xs).astype(int))

        seriler = []
        if kirilim != "Yok":
            k_meta = next(g for g in girdiler if g["ad"] == kirilim)
            sec_list = k_meta["secenekler"]
        else:
            sec_list = [None]

        for kat_val in sec_list:
            satirlar = []
            for x in xs:
                row = dict(taban_satir)
                row[secili_girdi] = int(x) if g_meta.get("tamsayi") else float(x)
                if kat_val is not None:
                    row[kirilim] = kat_val
                satirlar.append(row)
            df_s = pd.DataFrame(satirlar, columns=[g["ad"] for g in girdiler])
            if meta["gorev"] == "regresyon":
                ys = model.predict(df_s) / m["gosterim"]["carpan"]
                if m.get("negatif_olamaz"):
                    ys = np.maximum(ys, 0.0)
                y_baslik = f"Tahmin ({m['gosterim']['birim']})"
            else:
                if hasattr(model, "predict_proba") and len(model.classes_) == 2:
                    ys = model.predict_proba(df_s)[:, 1] * 100.0
                    y_baslik = "Pozitif Sınıf Olasılığı (%)"
                else:
                    ys = model.predict(df_s).astype(float)
                    y_baslik = "Tahmin Edilen Sınıf (0–4)"
            for xv, yv in zip(xs, ys):
                seriler.append({
                    secili_girdi: float(xv),
                    y_baslik: float(yv),
                    "Seri": str(kat_val) if kat_val is not None else "Model tahmini",
                })

        df_plot = pd.DataFrame(seriler)
        line_color = alt.Color("Seri:N", legend=alt.Legend(title=kirilim)) if kirilim != "Yok" else alt.value("#38BDF8" if r["alt_scheme"] == "dark" else "#00693E")
        chart = (
            alt.Chart(df_plot)
            .mark_line(strokeWidth=3, interpolate="monotone")
            .encode(
                x=alt.X(f"{secili_girdi}:Q", title=secili_girdi),
                y=alt.Y(f"{y_baslik}:Q", title=y_baslik, scale=alt.Scale(zero=False)),
                color=line_color,
                tooltip=[alt.Tooltip(f"{secili_girdi}:Q", format=".3g"), alt.Tooltip(f"{y_baslik}:Q", format=".2f"), "Seri"],
            )
            .properties(height=340, background=r["chart_bg"])
            .configure_axis(labelColor=r["chart_text"], titleColor=r["chart_text"], gridColor=r["chart_grid"])
            .configure_legend(labelColor=r["chart_text"], titleColor=r["chart_text"], orient="top")
            .configure_view(stroke=r["chart_grid"])
        )
        st.altair_chart(chart, use_container_width=True)

        if kirilim == "Yok":
            ilk, son = df_plot[y_baslik].iloc[0], df_plot[y_baslik].iloc[-1]
            yon = "artıyor" if son > ilk else ("azalıyor" if son < ilk else "sabit")
            st.markdown(
                f"""
                <div class="info-panel">
                    <strong>Özet:</strong> <code>{secili_girdi}</code> değeri
                    <strong>{g_meta['min']:g} → {g_meta['max']:g}</strong> aralığında değişirken
                    {y_baslik.lower()} <strong>{ilk:.2f} → {son:.2f}</strong> (<em>{yon}</em>).
                </div>
                """,
                unsafe_allow_html=True,
            )
        st.caption(
            "Bu grafik modelin ne öğrendiğini gösterir, gerçeği değil. Eğri fiziksel beklentiyle çelişiyorsa "
            "(ör. açıklık arttıkça sehim azalıyorsa) model o bölgede güvenilir değildir."
        )

    with tab2:
        st.markdown("İki farklı mühendislik tasarımını yan yana karşılaştırın:")
        taban = _varsayilan_satir(meta)
        col_a, col_b = st.columns(2)
        sa, sb = {}, {}
        for isim, col, hedef in [("Senaryo A", col_a, sa), ("Senaryo B", col_b, sb)]:
            with col:
                st.markdown(f"#### {isim}")
                for g in girdiler:
                    k = f"sen_{secili}_{isim}_{g['ad']}"
                    if g["tip"] == "kategori":
                        hedef[g["ad"]] = st.selectbox(g["ad"], g["secenekler"], index=g["secenekler"].index(taban[g["ad"]]), key=k)
                    elif g.get("tamsayi"):
                        hedef[g["ad"]] = int(st.number_input(g["ad"], value=int(taban[g["ad"]]), step=1, key=k))
                    else:
                        adim = max((g["max"] - g["min"]) / 50, 1e-4)
                        hedef[g["ad"]] = float(st.number_input(g["ad"], value=float(taban[g["ad"]]), step=float(f"{adim:.2g}"), key=k))
        df_cmp = pd.DataFrame([sa, sb], columns=[g["ad"] for g in girdiler])
        pa, pb = model.predict(df_cmp)
        m1, m2, m3 = st.columns(3)
        m1.metric("Senaryo A Tahmini", _tahmin_etiketi(secili, m, meta, pa))
        m2.metric("Senaryo B Tahmini", _tahmin_etiketi(secili, m, meta, pb))
        if meta["gorev"] == "regresyon":
            fark = (pb - pa) / m["gosterim"]["carpan"]
            yuzde = ((pb - pa) / pa * 100.0) if pa != 0 else 0.0
            m3.metric("Fark (B − A)", f"{fark:+.2f} {m['gosterim']['birim']}", f"{yuzde:+.1f}%")
        else:
            m3.metric("Sınıf Değişimi", f"{int(pb) - int(pa):+d} seviye")


sayfa()
