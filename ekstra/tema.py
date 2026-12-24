# -*- coding: utf-8 -*-
"""Açık/koyu tema, milimetrik kâğıt deseni ve ortak görsel yardımcılar."""
import base64
from pathlib import Path

import streamlit as st

ASSETS_DIR = Path(__file__).resolve().parent / "assets"


def logo_base64(dosya_adi: str) -> str:
    yol = ASSETS_DIR / dosya_adi
    if not yol.exists():
        return ""
    mime = "image/png" if yol.suffix.lower() == ".png" else "image/jpeg"
    veri = base64.b64encode(yol.read_bytes()).decode("ascii")
    return f"data:{mime};base64,{veri}"


def aktif_tema() -> str:
    qp = st.query_params.get("tema")
    if qp in ("acik", "koyu") and "tema_qp_applied" not in st.session_state:
        st.session_state["tema"] = qp
        st.session_state["tema_qp_applied"] = qp
    elif "tema" not in st.session_state:
        st.session_state["tema"] = "acik"
    return st.session_state["tema"]


def tema_renkleri() -> dict:
    if aktif_tema() == "koyu":
        return {
            "bg": "#0B1220",
            "bg_grid": "rgba(148, 163, 184, 0.06)",
            "bg_grid_major": "rgba(148, 163, 184, 0.11)",
            "sidebar": "#0F172A",
            "card": "#111C30",
            "card_border": "#24344D",
            "text": "#F1F5F9",
            "muted": "#94A3B8",
            "accent": "#38BDF8",
            "accent_soft": "rgba(56, 189, 248, 0.16)",
            "accent_text": "#7DD3FC",
            "green_bg": "rgba(16, 185, 129, 0.16)",
            "green_text": "#6EE7B7",
            "amber_bg": "rgba(245, 158, 11, 0.18)",
            "amber_text": "#FCD34D",
            "hero": "linear-gradient(135deg, #06281E 0%, #0D3B66 55%, #1E3A8A 100%)",
            "chart_bg": "#111C30",
            "chart_grid": "#24344D",
            "chart_text": "#E2E8F0",
            "alt_scheme": "dark",
        }
    return {
        "bg": "#F8FAFC",
        "bg_grid": "rgba(15, 23, 42, 0.04)",
        "bg_grid_major": "rgba(15, 23, 42, 0.08)",
        "sidebar": "#EEF3F8",
        "card": "#FFFFFF",
        "card_border": "#DCE4EE",
        "text": "#0F172A",
        "muted": "#475569",
        "accent": "#00693E",
        "accent_soft": "rgba(0, 105, 62, 0.10)",
        "accent_text": "#005A34",
        "green_bg": "rgba(16, 185, 129, 0.13)",
        "green_text": "#047857",
        "amber_bg": "rgba(217, 119, 6, 0.12)",
        "amber_text": "#B45309",
        "hero": "linear-gradient(135deg, #004D2E 0%, #0B3B66 60%, #1E3A8A 100%)",
        "chart_bg": "#FFFFFF",
        "chart_grid": "#E2E8F0",
        "chart_text": "#1E293B",
        "alt_scheme": "light",
    }


def css_uygula() -> None:
    """Milimetrik mühendislik kâğıdı arka planı ve kart stilleri."""
    r = tema_renkleri()
    koyu = aktif_tema() == "koyu"
    input_bg = "#0F172A" if koyu else "#FFFFFF"
    st.markdown(
        f"""
        <style>
        .stApp {{
            background-color: {r['bg']};
            background-image:
                linear-gradient({r['bg_grid_major']} 1px, transparent 1px),
                linear-gradient(90deg, {r['bg_grid_major']} 1px, transparent 1px),
                linear-gradient({r['bg_grid']} 1px, transparent 1px),
                linear-gradient(90deg, {r['bg_grid']} 1px, transparent 1px);
            background-size: 100px 100px, 100px 100px, 20px 20px, 20px 20px;
            color: {r['text']};
        }}
        [data-testid="stSidebar"] {{
            background-color: {r['sidebar']} !important;
            border-right: 1px solid {r['card_border']};
        }}
        [data-testid="stSidebar"] * {{
            color: {r['text']};
        }}
        [data-testid="stHeader"] {{
            background-color: transparent !important;
        }}
        h1, h2, h3, h4, label {{
            color: {r['text']};
        }}
        [data-testid="stMarkdownContainer"] p, [data-testid="stMarkdownContainer"] li {{
            color: {r['text']};
        }}
        [data-testid="stCaptionContainer"] {{
            color: {r['muted']} !important;
        }}
        [data-testid="stMetric"] {{
            background: {r['card']};
            border: 1px solid {r['card_border']};
            border-radius: 12px;
            padding: 0.9rem 1.05rem;
            box-shadow: 0 3px 12px rgba(15, 23, 42, 0.05);
        }}
        [data-testid="stMetricLabel"] p {{
            color: {r['muted']} !important;
            font-weight: 600;
        }}
        [data-testid="stMetricValue"] {{
            color: {r['text']} !important;
        }}
        .hero-box {{
            background: {r['hero']};
            padding: 1.7rem 2rem;
            border-radius: 16px;
            color: #FFFFFF;
            margin-bottom: 1.35rem;
            box-shadow: 0 10px 28px rgba(15, 23, 42, 0.16);
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 1.5rem;
        }}
        .hero-logo-wrap {{
            background: #FFFFFF;
            border-radius: 50%;
            padding: 5px;
            width: 86px;
            height: 86px;
            min-width: 86px;
            display: flex;
            align-items: center;
            justify-content: center;
            box-shadow: 0 4px 12px rgba(0, 0, 0, 0.22);
            overflow: hidden;
        }}
        .hero-logo-wrap img {{
            width: 100%;
            height: 100%;
            object-fit: contain;
            border-radius: 50%;
        }}
        .hero-center {{
            flex: 1;
            text-align: center;
        }}
        .hero-kicker {{
            font-size: 0.85rem;
            letter-spacing: 0.08em;
            text-transform: uppercase;
            color: #D1FAE5 !important;
            font-weight: 600;
            margin-bottom: 0.25rem;
        }}
        .hero-title {{
            margin: 0;
            font-size: 1.95rem;
            font-weight: 800;
            color: #FFFFFF !important;
            line-height: 1.2;
        }}
        .hero-sub {{
            margin: 0.45rem 0 0 0;
            font-size: 0.94rem;
            color: #E2E8F0 !important;
        }}
        .mod-card {{
            background: {r['card']};
            border: 1px solid {r['card_border']};
            border-radius: 13px;
            padding: 1rem 1.15rem;
            margin-bottom: 0.85rem;
            box-shadow: 0 3px 10px rgba(15, 23, 42, 0.04);
            transition: transform 0.15s ease, border-color 0.15s ease;
        }}
        .mod-card:hover {{
            border-color: {r['accent']};
        }}
        .mod-title {{
            font-weight: 700;
            font-size: 1.03rem;
            color: {r['text']};
            margin-bottom: 0.22rem;
        }}
        .mod-meta {{
            font-size: 0.86rem;
            color: {r['muted']};
            margin-bottom: 0.5rem;
            line-height: 1.4;
        }}
        .badge {{
            display: inline-block;
            padding: 0.16rem 0.55rem;
            border-radius: 999px;
            font-size: 0.75rem;
            font-weight: 600;
            margin-right: 0.32rem;
            margin-bottom: 0.2rem;
            background: {r['accent_soft']};
            color: {r['accent_text']};
        }}
        .badge-ok {{
            background: {r['green_bg']};
            color: {r['green_text']};
        }}
        .badge-amber {{
            background: {r['amber_bg']};
            color: {r['amber_text']};
        }}
        .info-panel {{
            background: {r['card']};
            border-left: 4px solid {r['accent']};
            border-top: 1px solid {r['card_border']};
            border-right: 1px solid {r['card_border']};
            border-bottom: 1px solid {r['card_border']};
            border-radius: 10px;
            padding: 0.9rem 1.15rem;
            margin: 0.5rem 0 0.9rem 0;
            font-size: 0.92rem;
            line-height: 1.5;
            color: {r['text']};
        }}
        .stNumberInput input, .stSelectbox div[data-baseweb="select"] > div {{
            background-color: {input_bg} !important;
            color: {r['text']} !important;
        }}
        [data-testid="stBaseButton-primary"], [data-testid="baseButton-primary"], button[kind="primary"] {{
            background-color: #1E40AF !important;
            border-color: #1E40AF !important;
            color: #FFFFFF !important;
        }}
        [data-testid="stBaseButton-primary"] *, [data-testid="baseButton-primary"] *, button[kind="primary"] * {{
            color: #FFFFFF !important;
        }}
        [data-testid="stBaseButton-secondary"], button[kind="secondary"] {{
            background-color: {r['card']} !important;
            border: 1px solid {r['card_border']} !important;
            color: {r['text']} !important;
        }}
        .sidebar-footer {{
            font-size: 0.78rem;
            color: {r['muted']};
            border-top: 1px solid {r['card_border']};
            padding-top: 0.65rem;
            margin-top: 0.65rem;
            line-height: 1.45;
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )


def tema_uygula() -> None:
    """pg.run() sonrasında çağrılır; tema CSS'i ve sidebar alt düğmesini ekler."""
    css_uygula()
    st.sidebar.markdown("---")
    etiket = "☀️ Açık temaya geç" if aktif_tema() == "koyu" else "🌙 Koyu temaya geç"
    if st.sidebar.button(etiket, use_container_width=True, key="btn_tema_degistir"):
        st.session_state["tema"] = "acik" if aktif_tema() == "koyu" else "koyu"
        st.query_params["tema"] = st.session_state["tema"]
        st.rerun()
    st.sidebar.markdown(
        """
        <div class="sidebar-footer">
            <strong>ÇÜ İnşaat Mühendisliği</strong><br/>
            Dönem Projesi · Bünyamin Kır<br/>
            Öğrenci No: 2022232055
        </div>
        """,
        unsafe_allow_html=True,
    )
