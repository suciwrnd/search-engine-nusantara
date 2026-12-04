"""
Nusantara Kisah — Vertical Search Engine Warisan Budaya, Sejarah & Folklor Indonesia
Desain Antarmuka: Merah Budaya Keraton, Kayu Soga & Corak Batik Kawung / Tenun Songket
Tipografi: Poppins | Kontras Tinggi | Tanpa Emoji | Performa Ringan & Cepat
"""
import html as H
import json
import math
import pickle
import re
import time
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
import pandas as pd
import streamlit as st

try:
    import plotly.graph_objects as go
    HAS_PLOTLY = True
except Exception:
    HAS_PLOTLY = False

try:
    from Sastrawi.Stemmer.StemmerFactory import StemmerFactory
    from Sastrawi.StopWordRemover.StopWordRemoverFactory import StopWordRemoverFactory
    HAS_SASTRAWI = True
except Exception:
    HAS_SASTRAWI = False

# ==============================================================================
# 1. KONFIGURASI HALAMAN (TANPA EMOJI)
# ==============================================================================
st.set_page_config(
    page_title="Nusantara Kisah | Mesin Pencari Budaya Indonesia",
    page_icon=None,
    layout="wide",
    initial_sidebar_state="expanded",
)


# ==============================================================================
# 2. HELPER RENDER HTML AMAN
# ==============================================================================
def render_html(markup: str) -> None:
    """Menghapus indentasi awal tiap baris agar parser Markdown tidak menganggap HTML sebagai blok kode."""
    cleaned = "\n".join(line.strip() for line in markup.splitlines() if line.strip())
    st.markdown(cleaned, unsafe_allow_html=True)


# ==============================================================================
# 3. SISTEM DESAIN & CSS GLOBAL (POPPINS, KONTRAS TINGGI, CORAK NUSANTARA)
# ==============================================================================
render_html(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;500;600;700;800&display=swap');

:root {
    --crimson-950: #3D070C;
    --crimson-900: #540B12;
    --crimson-800: #7A131B;
    --crimson-700: #8B151E;
    --crimson-600: #A61C27;
    --crimson-100: #FBEAE8;
    --crimson-200: #F3C6C1;

    --soga-950: #1E120F;
    --soga-900: #241411;
    --soga-800: #361F1A;
    --soga-700: #4E2F28;
    --soga-500: #6E534B;

    --jade-900: #103631;
    --jade-800: #194D46;
    --jade-700: #22665D;
    --jade-100: #E4F1EF;
    --jade-200: #B6D6D1;

    --lontar-bg: #FAF6F0;
    --lontar-soft: #F2E9DE;
    --card-white: #FFFFFF;
    --border-warm: #E2D3C3;
    --border-strong: #CBB5A0;
}

html, body, .stApp, [data-testid="stAppViewContainer"], [data-testid="stMain"],
button, input, select, textarea, table, th, td, label, p, span, div,
h1, h2, h3, h4, h5, h6 {
    font-family: 'Poppins', -apple-system, BlinkMacSystemFont, sans-serif !important;
}

.stApp, [data-testid="stAppViewContainer"], [data-testid="stMain"] {
    background-color: var(--lontar-bg) !important;
    background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='88' height='88' viewBox='0 0 88 88'%3E%3Cg fill='none' stroke='%238B151E' stroke-width='1' stroke-opacity='0.045'%3E%3Ccircle cx='44' cy='44' r='20'/%3E%3Cellipse cx='44' cy='24' rx='8' ry='16'/%3E%3Cellipse cx='44' cy='64' rx='8' ry='16'/%3E%3Cellipse cx='24' cy='44' rx='16' ry='8'/%3E%3Cellipse cx='64' cy='44' rx='16' ry='8'/%3E%3Ccircle cx='44' cy='44' r='3.5' fill='%238B151E' fill-opacity='0.05'/%3E%3Ccircle cx='0' cy='0' r='12'/%3E%3Ccircle cx='88' cy='0' r='12'/%3E%3Ccircle cx='0' cy='88' r='12'/%3E%3Ccircle cx='88' cy='88' r='12'/%3E%3C/g%3E%3C/svg%3E") !important;
    color: var(--soga-950) !important;
}

#MainMenu, footer, header[data-testid="stHeader"] {
    visibility: hidden;
    height: 0;
}

.block-container {
    padding-top: 1.4rem !important;
    padding-bottom: 3rem !important;
    max-width: 1320px !important;
}

[data-testid="stMain"] [data-testid="stWidgetLabel"] p,
[data-testid="stMain"] [data-testid="stCaptionContainer"] p,
[data-testid="stMain"] label {
    color: var(--soga-800) !important;
}

/* ================= SIDEBAR ================= */
section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #241411 0%, #2F1A16 58%, #4A0E14 100%) !important;
    border-right: 3px solid #8B151E !important;
}

section[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p,
section[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] li,
section[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] strong,
section[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] span,
section[data-testid="stSidebar"] label,
section[data-testid="stSidebar"] [data-testid="stWidgetLabel"] p,
section[data-testid="stSidebar"] [data-testid="stTickBarMin"],
section[data-testid="stSidebar"] [data-testid="stTickBarMax"],
section[data-testid="stSidebar"] [data-testid="stThumbValue"] {
    color: #FFFFFF !important;
}

section[data-testid="stSidebar"] hr {
    border-color: rgba(255, 255, 255, 0.16) !important;
    margin: 16px 0 !important;
}

section[data-testid="stSidebar"] div[data-baseweb="select"] > div {
    background-color: #361F1A !important;
    border: 1px solid #8A5147 !important;
    border-radius: 10px !important;
    color: #FFFFFF !important;
}
section[data-testid="stSidebar"] div[data-baseweb="select"] input,
section[data-testid="stSidebar"] div[data-baseweb="select"] span {
    color: #FFFFFF !important;
}
section[data-testid="stSidebar"] span[data-baseweb="tag"] {
    background-color: #8B151E !important;
    border: 1px solid #D45B65 !important;
    border-radius: 6px !important;
}
section[data-testid="stSidebar"] span[data-baseweb="tag"] span {
    color: #FFFFFF !important;
    font-weight: 500 !important;
    font-size: 0.78rem !important;
}

div[data-baseweb="popover"],
div[data-baseweb="popover"] ul,
ul[role="listbox"] {
    background-color: #FFFFFF !important;
    border: 1px solid #CBB5A0 !important;
    border-radius: 10px !important;
}
ul[role="listbox"] li,
div[data-baseweb="popover"] li {
    background-color: #FFFFFF !important;
    color: #1E120F !important;
    font-weight: 500 !important;
}
ul[role="listbox"] li:hover,
div[data-baseweb="popover"] li:hover {
    background-color: #FBEAE8 !important;
    color: #7A131B !important;
}

.sb-header-card {
    background: linear-gradient(135deg, #8B151E 0%, #540B12 100%);
    border: 1px solid rgba(255, 255, 255, 0.28);
    border-radius: 14px;
    padding: 16px 18px;
    margin-bottom: 18px;
    position: relative;
    overflow: hidden;
    box-shadow: 0 8px 20px -10px rgba(0, 0, 0, 0.55);
}
.sb-header-card::after {
    content: "";
    position: absolute;
    inset: 0;
    opacity: 0.14;
    background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='32' height='32' viewBox='0 0 32 32'%3E%3Cpath d='M16 2 L30 16 L16 30 L2 16 Z' fill='none' stroke='%23FFFFFF' stroke-width='1.5'/%3E%3Ccircle cx='16' cy='16' r='3.5' fill='%23FFFFFF'/%3E%3C/svg%3E");
}
.sb-kicker {
    font-size: 0.68rem;
    font-weight: 700;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    color: #F8D3CF !important;
    margin-bottom: 4px;
    position: relative;
    z-index: 1;
}
.sb-title {
    font-size: 1.06rem;
    font-weight: 700;
    color: #FFFFFF !important;
    margin: 0 0 4px 0;
    position: relative;
    z-index: 1;
}
.sb-desc {
    font-size: 0.78rem;
    line-height: 1.48;
    color: #FAF0EE !important;
    margin: 0;
    position: relative;
    z-index: 1;
}

.sb-stat-grid {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 8px;
    margin-top: 8px;
}
.sb-stat-box {
    background: rgba(255, 255, 255, 0.08);
    border: 1px solid rgba(255, 255, 255, 0.18);
    border-radius: 10px;
    padding: 10px 12px;
}
.sb-stat-box .val {
    font-size: 0.98rem;
    font-weight: 700;
    color: #FFFFFF !important;
    font-variant-numeric: tabular-nums;
}
.sb-stat-box .lbl {
    font-size: 0.7rem;
    color: #EBDAD6 !important;
    margin-top: 2px;
}

/* ================= HERO BANNER ================= */
[data-testid="stMain"] .hero-banner {
    background: linear-gradient(125deg, #4B0910 0%, #7A131B 48%, #9C1B26 78%, #241411 100%) !important;
    border-radius: 20px;
    padding: 30px 36px 40px 36px;
    position: relative;
    overflow: hidden;
    border: 1.5px solid #A82834;
    box-shadow: 0 18px 38px -18px rgba(84, 11, 18, 0.65);
    margin-bottom: 18px;
}
[data-testid="stMain"] .hero-banner::before {
    content: "";
    position: absolute;
    inset: 0;
    opacity: 0.11;
    pointer-events: none;
    background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='64' height='64' viewBox='0 0 64 64'%3E%3Cg fill='none' stroke='%23FFFFFF' stroke-width='1.4'%3E%3Cpath d='M32 4 C40 16, 40 24, 32 32 C24 24, 24 16, 32 4 Z'/%3E%3Cpath d='M32 60 C40 48, 40 40, 32 32 C24 40, 24 48, 32 60 Z'/%3E%3Cpath d='M4 32 C16 24, 24 24, 32 32 C24 40, 16 40, 4 32 Z'/%3E%3Cpath d='M60 32 C48 24, 40 24, 32 32 C40 40, 48 40, 60 32 Z'/%3E%3Ccircle cx='32' cy='32' r='3.5' fill='%23FFFFFF'/%3E%3Cpath d='M0 0 L16 16 M64 0 L48 16 M0 64 L16 48 M64 64 L48 48' stroke-opacity='0.55'/%3E%3C/g%3E%3C/svg%3E");
}
[data-testid="stMain"] .hero-banner::after {
    content: "";
    position: absolute;
    left: 0;
    right: 0;
    bottom: 0;
    height: 14px;
    background-color: rgba(24, 12, 10, 0.42);
    border-top: 1px solid rgba(255, 255, 255, 0.22);
    background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='44' height='14' viewBox='0 0 44 14'%3E%3Cpath d='M0 7 L11 2 L22 7 L11 12 Z M22 7 L33 2 L44 7 L33 12 Z' fill='none' stroke='%23FFFFFF' stroke-opacity='0.65' stroke-width='1.2'/%3E%3Ccircle cx='11' cy='7' r='1.6' fill='%23FFFFFF' fill-opacity='0.75'/%3E%3Ccircle cx='33' cy='7' r='1.6' fill='%23FFFFFF' fill-opacity='0.75'/%3E%3C/svg%3E");
}
[data-testid="stMain"] .hero-inner {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 28px;
    position: relative;
    z-index: 2;
}
[data-testid="stMain"] .hero-tag {
    display: inline-block;
    background: rgba(255, 255, 255, 0.16);
    border: 1px solid rgba(255, 255, 255, 0.36);
    color: #FFFFFF !important;
    font-size: 0.72rem;
    font-weight: 600;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    padding: 5px 14px;
    border-radius: 999px;
    margin-bottom: 12px;
}
[data-testid="stMain"] .hero-banner h1 {
    font-size: 2.3rem !important;
    font-weight: 800 !important;
    letter-spacing: -0.02em;
    line-height: 1.15 !important;
    color: #FFFFFF !important;
    text-shadow: 0 2px 12px rgba(24, 12, 10, 0.35);
    margin: 0 0 10px 0 !important;
}
[data-testid="stMain"] .hero-banner p {
    font-size: 0.96rem !important;
    line-height: 1.62 !important;
    color: #FFF4F2 !important;
    margin: 0 !important;
    max-width: 760px;
}
[data-testid="stMain"] .hero-banner strong {
    color: #FFFFFF !important;
    font-weight: 700 !important;
}
[data-testid="stMain"] .hero-pills {
    display: flex;
    gap: 10px;
    flex-wrap: wrap;
    margin-top: 18px;
}
[data-testid="stMain"] .hero-pill {
    background: rgba(24, 12, 10, 0.56);
    border: 1px solid rgba(255, 255, 255, 0.3);
    color: #FFFFFF !important;
    padding: 6px 14px;
    border-radius: 999px;
    font-size: 0.8rem;
    font-weight: 500;
}
[data-testid="stMain"] .hero-emblem-box {
    flex-shrink: 0;
    width: 114px;
    height: 128px;
    display: flex;
    align-items: center;
    justify-content: center;
    background: rgba(24, 12, 10, 0.45);
    border: 1.5px solid rgba(255, 255, 255, 0.32);
    border-radius: 16px;
    box-shadow: inset 0 0 20px rgba(0, 0, 0, 0.25);
}

/* ================= NAVIGASI TAB SEGMEN ================= */
.stTabs [data-baseweb="tab-list"] {
    gap: 8px !important;
    background-color: #EFE4D6 !important;
    padding: 6px !important;
    border-radius: 14px !important;
    border: 1px solid var(--border-warm) !important;
    margin-bottom: 14px !important;
}
.stTabs button[data-baseweb="tab"] {
    border-radius: 10px !important;
    padding: 10px 20px !important;
    margin: 0 !important;
    background-color: transparent !important;
    border: none !important;
    transition: background-color 0.15s ease !important;
}
.stTabs button[data-baseweb="tab"] p,
.stTabs button[data-baseweb="tab"] span,
.stTabs button[data-baseweb="tab"] div {
    font-weight: 600 !important;
    font-size: 0.88rem !important;
    color: #241411 !important;
}
.stTabs button[data-baseweb="tab"]:hover {
    background-color: rgba(139, 21, 30, 0.1) !important;
}
.stTabs button[data-baseweb="tab"]:hover p {
    color: #8B151E !important;
}
.stTabs button[data-baseweb="tab"][aria-selected="true"] {
    background-color: #8B151E !important;
    box-shadow: 0 4px 12px -4px rgba(139, 21, 30, 0.55) !important;
}
.stTabs button[data-baseweb="tab"][aria-selected="true"] p,
.stTabs button[data-baseweb="tab"][aria-selected="true"] span,
.stTabs button[data-baseweb="tab"][aria-selected="true"] div {
    color: #FFFFFF !important;
}
.stTabs [data-baseweb="tab-highlight"],
.stTabs [data-baseweb="tab-border"] {
    display: none !important;
}

/* ================= JUDUL SEKSI ================= */
.sec-heading {
    display: flex;
    align-items: center;
    gap: 12px;
    margin: 22px 0 12px 0;
}
.sec-heading .bar {
    width: 5px;
    height: 24px;
    border-radius: 4px;
    background: linear-gradient(180deg, #8B151E, #241411);
    flex-shrink: 0;
}
.sec-heading h3 {
    margin: 0 !important;
    font-size: 1.12rem !important;
    font-weight: 700 !important;
    color: #1E120F !important;
}
.sec-heading span.sub {
    font-size: 0.82rem;
    color: #6E534B !important;
    font-weight: 500;
}

/* ================= INPUT PENCARIAN & TOMBOL ================= */
[data-testid="stMain"] .stTextInput input {
    border-radius: 12px !important;
    border: 2px solid var(--border-strong) !important;
    padding: 14px 18px !important;
    font-size: 0.96rem !important;
    font-weight: 500 !important;
    background-color: #FFFFFF !important;
    color: #1E120F !important;
    height: 52px !important;
}
[data-testid="stMain"] .stTextInput input::placeholder {
    color: #7D645C !important;
    opacity: 1 !important;
}
[data-testid="stMain"] .stTextInput input:focus {
    border-color: var(--crimson-700) !important;
    box-shadow: 0 0 0 3px rgba(139, 21, 30, 0.16) !important;
}

[data-testid="stMain"] .stFormSubmitButton > button {
    border-radius: 12px !important;
    background: linear-gradient(135deg, #8B151E, #A61C27) !important;
    color: #FFFFFF !important;
    border: none !important;
    height: 52px !important;
    font-weight: 600 !important;
    font-size: 0.95rem !important;
    letter-spacing: 0.02em;
    box-shadow: 0 6px 16px -6px rgba(139, 21, 30, 0.65) !important;
}
[data-testid="stMain"] .stFormSubmitButton > button:hover {
    background: linear-gradient(135deg, #540B12, #8B151E) !important;
}
[data-testid="stMain"] .stFormSubmitButton > button p,
[data-testid="stMain"] .stFormSubmitButton > button span {
    color: #FFFFFF !important;
}

[data-testid="stMain"] .stButton > button {
    border-radius: 10px !important;
    border: 1px solid #DFCDBE !important;
    border-left: 4px solid #8B151E !important;
    background-color: #FFFFFF !important;
    color: #1E120F !important;
    font-weight: 500 !important;
    min-height: 46px !important;
    padding: 10px 16px !important;
    display: flex !important;
    align-items: center !important;
    justify-content: center !important;
    box-shadow: 0 2px 6px rgba(36, 20, 17, 0.06) !important;
    transition: all 0.15s ease !important;
}
[data-testid="stMain"] .stButton > button:hover {
    background-color: #FBEAE8 !important;
    border-color: #8B151E !important;
    transform: translateY(-1px);
}
[data-testid="stMain"] .stButton > button p {
    color: #1E120F !important;
    font-size: 0.85rem !important;
    font-weight: 500 !important;
    margin: 0 !important;
    line-height: 1.35 !important;
}
[data-testid="stMain"] .stButton > button:hover p {
    color: #7A131B !important;
    font-weight: 600 !important;
}

/* ================= KARTU KPI ================= */
.kpi-strip {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 14px;
    margin: 14px 0 18px 0;
}
.kpi-card {
    background: #FFFFFF;
    border: 1px solid var(--border-warm);
    border-top: 4px solid #8B151E;
    border-radius: 14px;
    padding: 15px 18px;
    box-shadow: 0 4px 14px -8px rgba(36, 20, 17, 0.18);
}
.kpi-card.jade-top {
    border-top-color: #194D46;
}
.kpi-card .k-label {
    font-size: 0.72rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    color: #6E534B !important;
}
.kpi-card .k-val {
    font-size: 1.48rem;
    font-weight: 700;
    color: #7A131B !important;
    margin: 4px 0 2px 0;
    font-variant-numeric: tabular-nums;
}
.kpi-card.jade-top .k-val {
    color: #194D46 !important;
}
.kpi-card .k-sub {
    font-size: 0.76rem;
    font-weight: 500;
    color: #361F1A !important;
}

/* ================= TOKEN CHIP ================= */
.token-bar {
    background: #FFFFFF;
    border: 1px solid var(--border-warm);
    border-radius: 12px;
    padding: 10px 16px;
    margin: 12px 0;
    display: flex;
    align-items: center;
    flex-wrap: wrap;
    gap: 8px;
    font-size: 0.82rem;
    color: #1E120F !important;
}
.token-bar strong {
    color: #1E120F !important;
}
.token-chip {
    background: #FBEAE8;
    color: #7A131B !important;
    border: 1px solid #F3C6C1;
    padding: 3px 10px;
    border-radius: 6px;
    font-weight: 600;
    font-size: 0.78rem;
}

/* ================= HEADER KOLOM PERBANDINGAN ALGORITMA ================= */
[data-testid="stMain"] .algo-header-red {
    background: linear-gradient(125deg, #540B12 0%, #8B151E 65%, #A61C27 100%) !important;
    border-radius: 14px;
    padding: 16px 20px;
    margin-bottom: 14px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    position: relative;
    overflow: hidden;
    border-bottom: 4px solid #241411;
    box-shadow: 0 8px 20px -10px rgba(139, 21, 30, 0.5);
}
[data-testid="stMain"] .algo-header-red::after {
    content: "";
    position: absolute;
    inset: 0;
    opacity: 0.12;
    pointer-events: none;
    background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='32' height='32' viewBox='0 0 32 32'%3E%3Cpath d='M0 16 L16 0 L32 16 L16 32 Z' fill='none' stroke='%23FFFFFF' stroke-width='1.5'/%3E%3C/svg%3E");
}
[data-testid="stMain"] .algo-header-jade {
    background: linear-gradient(125deg, #103631 0%, #194D46 65%, #22665D 100%) !important;
    border-radius: 14px;
    padding: 16px 20px;
    margin-bottom: 14px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    position: relative;
    overflow: hidden;
    border-bottom: 4px solid #241411;
    box-shadow: 0 8px 20px -10px rgba(25, 77, 70, 0.5);
}
[data-testid="stMain"] .algo-header-jade::after {
    content: "";
    position: absolute;
    inset: 0;
    opacity: 0.12;
    pointer-events: none;
    background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='32' height='32' viewBox='0 0 32 32'%3E%3Ccircle cx='16' cy='16' r='11' fill='none' stroke='%23FFFFFF' stroke-width='1.5'/%3E%3Ccircle cx='16' cy='16' r='3' fill='%23FFFFFF'/%3E%3C/svg%3E");
}
[data-testid="stMain"] .algo-header-red h3,
[data-testid="stMain"] .algo-header-jade h3 {
    margin: 0 !important;
    font-size: 1.08rem !important;
    font-weight: 700 !important;
    color: #FFFFFF !important;
    position: relative;
    z-index: 1;
}
[data-testid="stMain"] .algo-header-red small,
[data-testid="stMain"] .algo-header-jade small {
    color: #F7EAE8 !important;
    font-size: 0.78rem !important;
    display: block;
    margin-top: 2px;
    position: relative;
    z-index: 1;
}
[data-testid="stMain"] .algo-latency {
    background: rgba(255, 255, 255, 0.18);
    border: 1px solid rgba(255, 255, 255, 0.35);
    color: #FFFFFF !important;
    padding: 5px 12px;
    border-radius: 999px;
    font-size: 0.76rem;
    font-weight: 600;
    font-variant-numeric: tabular-nums;
    position: relative;
    z-index: 1;
}

/* ================= KARTU HASIL PENCARIAN ================= */
.result-card {
    background: #FFFFFF;
    border: 1px solid var(--border-warm);
    border-radius: 14px;
    padding: 16px 18px;
    margin-bottom: 12px;
    transition: transform 0.15s ease, box-shadow 0.15s ease, border-color 0.15s ease;
    box-shadow: 0 4px 12px -6px rgba(36, 20, 17, 0.12);
}
.result-card.side-red {
    border-left: 5px solid #8B151E;
}
.result-card.side-jade {
    border-left: 5px solid #194D46;
}
.result-card:hover {
    transform: translateY(-2px);
    border-color: #8B151E;
    box-shadow: 0 10px 24px -12px rgba(139, 21, 30, 0.28);
}
.result-top {
    display: flex;
    gap: 14px;
    align-items: flex-start;
}
.rank-badge {
    min-width: 36px;
    height: 36px;
    border-radius: 10px;
    display: flex;
    align-items: center;
    justify-content: center;
    font-weight: 700;
    font-size: 0.88rem;
    color: #FFFFFF !important;
    flex-shrink: 0;
    font-variant-numeric: tabular-nums;
}
.side-red .rank-badge {
    background: linear-gradient(135deg, #8B151E, #A61C27);
}
.side-jade .rank-badge {
    background: linear-gradient(135deg, #194D46, #22665D);
}
.result-title {
    font-weight: 700;
    font-size: 1.0rem;
    color: #1E120F !important;
    text-decoration: none;
    line-height: 1.38;
    display: block;
}
.result-title:hover {
    color: #8B151E !important;
    text-decoration: underline;
}
.result-meta {
    display: flex;
    gap: 6px;
    flex-wrap: wrap;
    margin: 8px 0 8px 0;
}
.badge {
    padding: 3px 10px;
    border-radius: 6px;
    font-size: 0.72rem;
    font-weight: 600;
    border: 1px solid var(--border-warm);
    background: var(--lontar-soft);
    color: #361F1A !important;
}
.badge.cat-budaya {
    background: #FBEAE8;
    color: #7A131B !important;
    border-color: #F3C6C1;
}
.badge.cat-sejarah {
    background: #EFE4DC;
    color: #4A251D !important;
    border-color: #D2B8A8;
}
.badge.cat-cerita_rakyat {
    background: #E4F1EF;
    color: #194D46 !important;
    border-color: #B6D6D1;
}
.badge.score-dark {
    background: #241411;
    color: #FFFFFF !important;
    border-color: #241411;
    font-variant-numeric: tabular-nums;
}
.badge.rank-shift {
    background: #FFF5F4;
    color: #8B151E !important;
    border-color: #E5B2AE;
}
.result-snippet {
    font-size: 0.86rem;
    line-height: 1.62;
    color: #3E2B26 !important;
}
mark.hl-term {
    background-color: #F9D8D5;
    color: #540B12 !important;
    padding: 1px 4px;
    border-radius: 4px;
    font-weight: 600;
    border-bottom: 1.5px solid #8B151E;
}

/* ================= TABEL KUSTOM ================= */
.nusantara-table-wrap {
    width: 100%;
    overflow-x: auto;
    border-radius: 14px;
    border: 1px solid var(--border-warm);
    background: #FFFFFF;
    box-shadow: 0 6px 20px -10px rgba(36, 20, 17, 0.16);
    margin: 10px 0 22px 0;
}
.nusantara-table {
    width: 100%;
    border-collapse: collapse;
    font-size: 0.86rem;
    color: #1E120F !important;
}
.nusantara-table thead tr {
    background: linear-gradient(90deg, #540B12 0%, #8B151E 65%, #241411 100%) !important;
}
.nusantara-table th {
    padding: 14px 16px;
    font-weight: 600;
    font-size: 0.78rem;
    text-transform: uppercase;
    letter-spacing: 0.05em;
    color: #FFFFFF !important;
    border-bottom: 3px solid #241411;
    white-space: nowrap;
}
.nusantara-table th.num, .nusantara-table td.num {
    text-align: right;
    font-variant-numeric: tabular-nums;
}
.nusantara-table th.center, .nusantara-table td.center {
    text-align: center;
}
.nusantara-table tbody tr {
    border-bottom: 1px solid #EFE4D8;
    transition: background-color 0.12s ease;
}
.nusantara-table tbody tr:nth-child(even) {
    background-color: #FAF6F0;
}
.nusantara-table tbody tr:hover {
    background-color: #FBEAE8;
}
.nusantara-table td {
    padding: 13px 16px;
    color: #1E120F !important;
    vertical-align: middle;
}
.nusantara-table td.cell-win {
    background-color: #FBEAE8 !important;
    color: #7A131B !important;
    font-weight: 700 !important;
}
.win-tag {
    display: inline-block;
    background: #8B151E;
    color: #FFFFFF !important;
    font-size: 0.65rem;
    font-weight: 700;
    letter-spacing: 0.05em;
    padding: 2px 7px;
    border-radius: 4px;
    margin-left: 6px;
    vertical-align: middle;
}
.algo-dot-red {
    display: inline-block;
    width: 10px;
    height: 10px;
    border-radius: 3px;
    background: #8B151E;
    margin-right: 8px;
}
.algo-dot-jade {
    display: inline-block;
    width: 10px;
    height: 10px;
    border-radius: 3px;
    background: #194D46;
    margin-right: 8px;
}
.tbl-link {
    color: #7A131B !important;
    font-weight: 600;
    text-decoration: none;
}
.tbl-link:hover {
    text-decoration: underline;
}

.empty-state {
    background: #FFFFFF;
    border: 1.5px dashed #CBB5A0;
    border-radius: 16px;
    padding: 36px 24px;
    text-align: center;
    margin-top: 14px;
}
.empty-state h4 {
    margin: 0 0 6px 0 !important;
    font-size: 1.05rem !important;
    font-weight: 700 !important;
    color: #1E120F !important;
}
.empty-state p {
    margin: 0 !important;
    font-size: 0.88rem !important;
    color: #6E534B !important;
}

.method-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(260px, 1fr));
    gap: 16px;
    margin-top: 12px;
}
.method-card {
    background: #FFFFFF;
    border: 1px solid var(--border-warm);
    border-top: 4px solid #8B151E;
    border-radius: 14px;
    padding: 18px 20px;
    box-shadow: 0 4px 14px -8px rgba(36, 20, 17, 0.15);
}
.method-card .step-num {
    display: inline-block;
    background: #FBEAE8;
    color: #7A131B !important;
    font-weight: 700;
    font-size: 0.72rem;
    letter-spacing: 0.06em;
    text-transform: uppercase;
    padding: 3px 10px;
    border-radius: 6px;
    margin-bottom: 8px;
}
.method-card h4 {
    margin: 0 0 6px 0 !important;
    font-size: 0.98rem !important;
    font-weight: 700 !important;
    color: #1E120F !important;
}
.method-card p {
    margin: 0 !important;
    font-size: 0.84rem !important;
    line-height: 1.58 !important;
    color: #3E2B26 !important;
}

[data-testid="stMain"] div[data-baseweb="select"] > div,
[data-testid="stMain"] [data-testid="stNumberInput"] input {
    background-color: #FFFFFF !important;
    border: 1.5px solid var(--border-strong) !important;
    border-radius: 10px !important;
    color: #1E120F !important;
}
[data-testid="stMain"] div[data-baseweb="select"] span {
    color: #1E120F !important;
    font-weight: 500 !important;
}
</style>
"""
)


# ==============================================================================
# 4. PEMUATAN KORPUS, INDEKS & HASIL EVALUASI (DI-CACHE SEKALI SAJA)
# ==============================================================================
def resolve_path(filename: str) -> Path | None:
    for candidate in (Path("artifacts") / filename, Path(filename)):
        if candidate.exists():
            return candidate
    return None


@st.cache_resource(show_spinner="Memuat indeks budaya dan model pencarian...")
def load_resources():
    corpus_path = resolve_path("corpus.jsonl")
    if corpus_path is None:
        return None

    docs = [json.loads(line) for line in open(corpus_path, encoding="utf-8") if line.strip()]

    cfg_path = resolve_path("config.json")
    cfg = json.load(open(cfg_path, encoding="utf-8")) if cfg_path else {"extra_stop": [], "k1": 1.5, "b": 0.75}

    ev_path = resolve_path("eval_results.json")
    ev = json.load(open(ev_path, encoding="utf-8")) if ev_path else None

    if HAS_SASTRAWI:
        stop = set(StopWordRemoverFactory().get_stop_words()) | set(cfg.get("extra_stop", []))
        stemmer = StemmerFactory().create_stemmer()
    else:
        stop = set(cfg.get("extra_stop", [])) | {
            "yang", "dan", "di", "ke", "dari", "ini", "itu", "dengan", "untuk",
            "pada", "adalah", "sebagai", "dalam", "juga", "atau", "oleh", "akan"
        }
        stemmer = None

    idx_path = resolve_path("index.pkl")
    if idx_path is not None:
        with open(idx_path, "rb") as f:
            idx = pickle.load(f)
    else:
        postings = defaultdict(dict)
        doc_len = []
        for i, d in enumerate(docs):
            raw = H.unescape(f"{d.get('title', '')} {d.get('text', '')}").lower()
            raw = re.sub(r"https?://\S+|www\.\S+|<[^>]+>", " ", raw)
            toks = [t for t in re.sub(r"[^a-z0-9]+", " ", raw).split() if len(t) > 1 and t not in stop]
            doc_len.append(len(toks))
            for term, tf in Counter(toks).items():
                postings[term][i] = tf
        N = len(docs)
        avgdl = float(np.mean(doc_len)) if N else 1.0
        df = {t: len(p) for t, p in postings.items()}
        idf_tfidf = {t: math.log(N / freq) + 1.0 for t, freq in df.items()}
        idf_bm25 = {t: math.log((N - freq + 0.5) / (freq + 0.5) + 1.0) for t, freq in df.items()}
        doc_norm = []
        for i, d in enumerate(docs):
            raw = H.unescape(f"{d.get('title', '')} {d.get('text', '')}").lower()
            raw = re.sub(r"https?://\S+|www\.\S+|<[^>]+>", " ", raw)
            toks = [t for t in re.sub(r"[^a-z0-9]+", " ", raw).split() if len(t) > 1 and t not in stop]
            sq = sum(((1 + math.log(tf)) * idf_tfidf[t]) ** 2 for t, tf in Counter(toks).items())
            doc_norm.append(math.sqrt(sq))
        idx = dict(
            N=N,
            avgdl=avgdl,
            doc_len=doc_len,
            postings=dict(postings),
            df=df,
            idf_tfidf=idf_tfidf,
            idf_bm25=idf_bm25,
            doc_norm=doc_norm,
        )

    # Ringkasan metadata ringan untuk Tab 3 agar tidak menyalin teks artikel berulang kali
    meta_rows = []
    for d in docs:
        meta_rows.append({
            "id": d.get("id", "-"),
            "sumber": d.get("sumber", d.get("source", "Lainnya")),
            "kategori": d.get("kategori", "budaya"),
            "title": d.get("title", "Tanpa Judul"),
            "url": d.get("url", "#"),
            "n_words": int(d.get("n_words", len(d.get("text", "").split()))),
        })
    meta_df = pd.DataFrame(meta_rows)

    return dict(
        cfg=cfg,
        idx=idx,
        docs=docs,
        meta_df=meta_df,
        ev=ev,
        stop=stop,
        stemmer=stemmer,
        stem_cache={},
        norm=np.array(idx["doc_norm"], dtype=np.float64),
        dl=np.array(idx["doc_len"], dtype=np.float64),
    )


R = load_resources()
if R is None:
    st.error("File `artifacts/corpus.jsonl` atau `corpus.jsonl` belum ditemukan. Jalankan notebook terlebih dahulu.")
    st.stop()


def stem_word(w: str) -> str:
    if R["stemmer"] is None:
        return w
    c = R["stem_cache"]
    if w not in c:
        c[w] = R["stemmer"].stem(w) if w.isalpha() else w
    return c[w]


def clean_text(t: str) -> str:
    t = H.unescape(t).lower()
    t = re.sub(r"https?://\S+|www\.\S+", " ", t)
    t = re.sub(r"<[^>]+>", " ", t)
    return re.sub(r"[^a-z0-9]+", " ", t)


def preprocess(text: str) -> tuple[list[str], list[str]]:
    raw_toks = [t for t in clean_text(text).split() if len(t) > 1 and t not in R["stop"]]
    stemmed = [stem_word(t) for t in raw_toks]
    stemmed = [t for t in stemmed if len(t) > 1 and t not in R["stop"]]
    return stemmed, raw_toks


# ==============================================================================
# 5. ALGORITMA PENCARIAN (TF-IDF COSINE VSM VS OKAPI BM25)
# ==============================================================================
def search_tfidf(q_terms: list[str], k: int):
    P, idf, norm = R["idx"]["postings"], R["idx"]["idf_tfidf"], R["norm"]
    scores, qn2 = defaultdict(float), 0.0
    for t, f in Counter(q_terms).items():
        if t not in P:
            continue
        wq = (1.0 + math.log(f)) * idf[t]
        qn2 += wq * wq
        for d, tf in P[t].items():
            scores[int(d)] += wq * (1.0 + math.log(tf)) * idf[t]
    qn = math.sqrt(qn2) or 1.0
    ranked = sorted(
        ((d, s / (qn * norm[d])) for d, s in scores.items() if norm[d] > 0),
        key=lambda x: (-x[1], x[0]),
    )
    return ranked[:k]


def search_bm25(q_terms: list[str], k: int, k1: float, b: float):
    P, idf, dl, avgdl = R["idx"]["postings"], R["idx"]["idf_bm25"], R["dl"], R["idx"]["avgdl"]
    scores = defaultdict(float)
    for t in set(q_terms):
        if t not in P:
            continue
        for d, tf in P[t].items():
            di = int(d)
            scores[di] += idf[t] * tf * (k1 + 1.0) / (tf + k1 * (1.0 - b + b * dl[di] / avgdl))
    return sorted(scores.items(), key=lambda x: (-x[1], x[0]))[:k]


@st.cache_data(show_spinner=False, max_entries=128)
def run_comparison_cached(query: str, k: int, k1: float, b: float, sources_tuple: tuple[str, ...]):
    q_stemmed, q_raw = preprocess(query)
    sources_set = set(sources_tuple)
    out = {}
    for name in ("tfidf", "bm25"):
        t0 = time.perf_counter()
        res = search_tfidf(q_stemmed, 300) if name == "tfidf" else search_bm25(q_stemmed, 300, k1, b)
        res = [(d, s) for d, s in res if R["docs"][d].get("sumber", R["docs"][d].get("source")) in sources_set][:k]
        out[name] = (res, (time.perf_counter() - t0) * 1000)
    return q_stemmed, q_raw, out


# ==============================================================================
# 6. SNIPPET SUPER CEPAT (TANPA MEMANGGIL SASTRAWI BERULANG PADA RIBUAN KATA)
# ==============================================================================
def section_header(title: str, subtitle: str = ""):
    sub_html = f'<span class="sub"> &mdash; {H.escape(subtitle)}</span>' if subtitle else ""
    render_html(f'<div class="sec-heading"><div class="bar"></div><h3>{H.escape(title)}{sub_html}</h3></div>')


def make_snippet(text: str, q_terms: list[str], raw_terms: list[str], width: int = 280) -> str:
    qs = {t for t in q_terms if t}
    rqs = {t for t in raw_terms if t}
    roots = [t for t in qs if len(t) >= 4]
    all_exact = qs | rqs

    # Cukup pindai 4.500 karakter awal agar waktu eksekusi < 0.3 ms per dokumen
    sents = re.split(r"(?<=[.!?])\s+|\n", text[:4500])
    best, best_s = (sents[0] if sents else ""), -1

    for s in sents[:40]:
        if len(s) <= 40:
            continue
        low = s.lower()
        if not any(rt in low for rt in roots) and not any(t in low for t in all_exact):
            continue
        words = re.findall(r"[a-z0-9]+", low)
        sc = sum(1 for w in words if w in all_exact or any(rt in w for rt in roots))
        if sc > best_s:
            best, best_s = s, sc
            if best_s >= len(qs) + 1:
                break

    best = best.strip()
    if len(best) > width:
        best = best[:width].rsplit(" ", 1)[0] + " ..."

    parts = re.split(r"([A-Za-z0-9]+)", best)
    out = []
    for p in parts:
        if p and p[0].isalnum():
            pl = p.lower()
            if pl in all_exact or any(rt in pl for rt in roots):
                out.append(f'<mark class="hl-term">{H.escape(p)}</mark>')
                continue
        out.append(H.escape(p))
    return "".join(out)


CAT_LABEL = {"budaya": "Budaya", "sejarah": "Sejarah", "cerita_rakyat": "Cerita Rakyat"}


def render_doc_card(
    rank: int,
    d: int,
    score: float,
    q_terms: list[str],
    raw_terms: list[str],
    other_rank: int | None,
    side: str,
) -> str:
    doc = R["docs"][d]
    cat = doc.get("kategori", "budaya")
    sumber = doc.get("sumber", doc.get("source", "Korpus"))
    n_words = doc.get("n_words", len(doc.get("text", "").split()))
    other_name = "BM25" if side == "side-red" else "TF-IDF"

    if other_rank:
        diff = other_rank - rank
        if diff > 0:
            shift_txt = f"Peringkat #{other_rank} di {other_name} (Naik +{diff})"
        elif diff < 0:
            shift_txt = f"Peringkat #{other_rank} di {other_name} (Turun {diff})"
        else:
            shift_txt = f"Peringkat sama (#{other_rank}) di {other_name}"
        overlap_badge = f'<span class="badge rank-shift">{shift_txt}</span>'
    else:
        overlap_badge = f'<span class="badge">Khusus di {"TF-IDF" if side == "side-red" else "BM25"}</span>'

    raw_card = f"""
<div class="result-card {side}">
<div class="result-top">
<div class="rank-badge">#{rank}</div>
<div style="flex:1; min-width:0;">
<a class="result-title" href="{H.escape(doc.get('url', '#'))}" target="_blank">{H.escape(doc.get('title', 'Tanpa Judul'))}</a>
<div class="result-meta">
<span class="badge cat-{H.escape(cat)}">{CAT_LABEL.get(cat, cat)}</span>
<span class="badge">{H.escape(sumber)}</span>
<span class="badge">{n_words} kata</span>
<span class="badge score-dark">Skor {score:.4f}</span>
{overlap_badge}
</div>
<div class="result-snippet">{make_snippet(doc.get('text', ''), q_terms, raw_terms)}</div>
</div>
</div>
</div>
"""
    return "\n".join(line.strip() for line in raw_card.splitlines() if line.strip())


# ==============================================================================
# 7. VISUALISASI & TABEL STATIS DI-CACHE AGAR TIDAK DIHITUNG ULANG SAAT CARI
# ==============================================================================
@st.cache_resource(show_spinner=False)
def build_eval_artifacts():
    if not ev:
        return None
    mode_str = "Penilaian Relevansi Manual (qrels_manual.csv)" if ev.get("mode") == "manual" else "Ground Truth Otomatis"
    summ = pd.DataFrame(ev["summary"]).set_index("algoritma")
    best_algo = summ.idxmax()

    highlight_metrics = [m for m in ["MAP", "nDCG@10", "MRR", "P@10"] if m in summ.columns]
    kpi_cards_html = []
    for m in highlight_metrics:
        win = best_algo[m]
        val = summ.loc[win, m]
        card_cls = "kpi-card" if win == "TF-IDF (VSM)" else "kpi-card jade-top"
        kpi_cards_html.append(
            f'<div class="{card_cls}">'
            f'<div class="k-label">{H.escape(m)} Tertinggi</div>'
            f'<div class="k-val">{val:.4f}</div>'
            f'<div class="k-sub">Unggul: {H.escape(win)}</div>'
            f'</div>'
        )
    kpi_html = f'<div class="kpi-strip">{"".join(kpi_cards_html)}</div>'

    metric_cols = list(summ.columns)
    th_cells = "".join(f'<th class="num">{H.escape(m)}</th>' for m in metric_cols)
    tbody_rows = []
    for algo_name in summ.index:
        dot_cls = "algo-dot-red" if "TF-IDF" in algo_name else "algo-dot-jade"
        tds = [f'<td><span class="{dot_cls}"></span><strong>{H.escape(algo_name)}</strong></td>']
        for m in metric_cols:
            val = float(summ.loc[algo_name, m])
            if best_algo[m] == algo_name:
                tds.append(f'<td class="num cell-win">{val:.4f}<span class="win-tag">UNGGUL</span></td>')
            else:
                tds.append(f'<td class="num">{val:.4f}</td>')
        tbody_rows.append(f'<tr>{"".join(tds)}</tr>')

    summary_table_html = f"""
    <div class="nusantara-table-wrap">
      <table class="nusantara-table">
        <thead><tr><th>Algoritma Temu-Kembali</th>{th_cells}</tr></thead>
        <tbody>{"".join(tbody_rows)}</tbody>
      </table>
    </div>
    """

    fig_eval = None
    if HAS_PLOTLY:
        fig_eval = go.Figure()
        if "TF-IDF (VSM)" in summ.index:
            fig_eval.add_trace(
                go.Bar(
                    name="TF-IDF (VSM)",
                    x=metric_cols,
                    y=[float(summ.loc["TF-IDF (VSM)", m]) for m in metric_cols],
                    marker_color="#8B151E",
                    text=[f"{float(summ.loc['TF-IDF (VSM)', m]):.4f}" for m in metric_cols],
                    textposition="outside",
                    textfont=dict(family="Poppins", size=11, color="#1E120F"),
                )
            )
        if "Okapi BM25" in summ.index:
            fig_eval.add_trace(
                go.Bar(
                    name="Okapi BM25",
                    x=metric_cols,
                    y=[float(summ.loc["Okapi BM25", m]) for m in metric_cols],
                    marker_color="#194D46",
                    text=[f"{float(summ.loc['Okapi BM25', m]):.4f}" for m in metric_cols],
                    textposition="outside",
                    textfont=dict(family="Poppins", size=11, color="#1E120F"),
                )
            )
        fig_eval.update_layout(
            barmode="group",
            bargap=0.24,
            bargroupgap=0.08,
            yaxis=dict(
                title="Skor Evaluasi (0.00 - 1.00)",
                range=[0, 1.12],
                gridcolor="#E8DDD0",
                tickfont=dict(color="#1E120F"),
                title_font=dict(color="#1E120F"),
            ),
            xaxis=dict(tickfont=dict(color="#1E120F", size=12)),
            plot_bgcolor="#FFFFFF",
            paper_bgcolor="#FAF6F0",
            font=dict(family="Poppins", color="#1E120F"),
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1, font=dict(color="#1E120F")),
            margin=dict(l=20, r=20, t=40, b=20),
            height=410,
        )

    pq_table_html = None
    pq = pd.DataFrame(ev["per_query"])
    if not pq.empty and "AP" in pq.columns:
        ap_piv = pq.pivot(index="kueri", columns="algoritma", values="AP")
        ndcg_piv = pq.pivot(index="kueri", columns="algoritma", values="nDCG@10") if "nDCG@10" in pq.columns else None
        pq_rows = []
        for q_text in ap_piv.index:
            ap_t = float(ap_piv.loc[q_text, "TF-IDF (VSM)"]) if "TF-IDF (VSM)" in ap_piv.columns else 0.0
            ap_b = float(ap_piv.loc[q_text, "Okapi BM25"]) if "Okapi BM25" in ap_piv.columns else 0.0
            nd_t = float(ndcg_piv.loc[q_text, "TF-IDF (VSM)"]) if (ndcg_piv is not None and "TF-IDF (VSM)" in ndcg_piv.columns) else 0.0
            nd_b = float(ndcg_piv.loc[q_text, "Okapi BM25"]) if (ndcg_piv is not None and "Okapi BM25" in ndcg_piv.columns) else 0.0

            if ap_t > ap_b + 1e-6:
                winner_badge = '<span class="badge cat-budaya">TF-IDF Unggul</span>'
            elif ap_b > ap_t + 1e-6:
                winner_badge = '<span class="badge cat-cerita_rakyat">BM25 Unggul</span>'
            else:
                winner_badge = '<span class="badge">Seimbang</span>'

            cls_t = "num cell-win" if ap_t > ap_b + 1e-6 else "num"
            cls_b = "num cell-win" if ap_b > ap_t + 1e-6 else "num"
            pq_rows.append(
                f"<tr><td><strong>{H.escape(str(q_text))}</strong></td>"
                f'<td class="{cls_t}">{ap_t:.4f}</td><td class="{cls_b}">{ap_b:.4f}</td>'
                f'<td class="num">{nd_t:.4f}</td><td class="num">{nd_b:.4f}</td>'
                f'<td class="center">{winner_badge}</td></tr>'
            )
        pq_table_html = f"""
        <div class="nusantara-table-wrap">
          <table class="nusantara-table">
            <thead>
              <tr>
                <th>Kueri Benchmark</th><th class="num">AP (TF-IDF)</th><th class="num">AP (BM25)</th>
                <th class="num">nDCG@10 (TF-IDF)</th><th class="num">nDCG@10 (BM25)</th><th class="center">Status Perbandingan</th>
              </tr>
            </thead>
            <tbody>{"".join(pq_rows)}</tbody>
          </table>
        </div>
        """

    grid_table_html = None
    if "bm25_grid" in ev and ev["bm25_grid"]:
        grid_df = pd.DataFrame(ev["bm25_grid"])
        g_min = float(grid_df.min().min())
        g_max = float(grid_df.max().max())
        g_span = (g_max - g_min) or 1.0
        b_headers = "".join(f'<th class="num">b = {H.escape(str(col_b))}</th>' for col_b in grid_df.columns)
        g_rows = []
        for idx_k1 in grid_df.index:
            cells = [f"<td><strong>k1 = {H.escape(str(idx_k1))}</strong></td>"]
            for col_b in grid_df.columns:
                v = float(grid_df.loc[idx_k1, col_b])
                ratio = (v - g_min) / g_span
                if ratio >= 0.75:
                    bg, fg = "#8B151E", "#FFFFFF"
                elif ratio >= 0.45:
                    bg, fg = "#F3C6C1", "#540B12"
                else:
                    bg, fg = "#FAF6F0", "#1E120F"
                cells.append(
                    f'<td class="num" style="background-color:{bg} !important; color:{fg} !important; font-weight:600;">{v:.4f}</td>'
                )
            g_rows.append(f"<tr>{''.join(cells)}</tr>")
        grid_table_html = f"""
        <div class="nusantara-table-wrap">
          <table class="nusantara-table">
            <thead><tr><th>Parameter k1 / b</th>{b_headers}</tr></thead>
            <tbody>{"".join(g_rows)}</tbody>
          </table>
        </div>
        """

    return dict(
        mode_str=mode_str,
        n_queries=len(ev.get("queries", [])),
        kpi_html=kpi_html,
        summary_table_html=summary_table_html,
        summ=summ,
        fig_eval=fig_eval,
        pq_table_html=pq_table_html,
        grid_table_html=grid_table_html,
    )


@st.cache_resource(show_spinner=False)
def build_corpus_charts():
    meta_df = R["meta_df"]
    vc = meta_df["sumber"].value_counts()
    hist, edges = np.histogram(meta_df["n_words"].clip(upper=3000), bins=18)
    bin_labels = [f"{int(edges[i])}-{int(edges[i+1])}" for i in range(len(hist))]
    topic_keywords = [
        "masyarakat", "rakyat", "budaya", "raja", "sejarah", "cerita", "desa",
        "jawa", "daerah", "belanda", "waris", "kisah", "legenda", "pahlawan",
        "suku", "tradisi", "candi", "adat", "islam", "nusantara", "seni",
        "tari", "sultan", "majapahit", "upacara", "kuliner", "keraton", "wayang", "batik",
    ]
    df_map = R["idx"]["df"]
    top_terms = sorted(
        [(t, df_map[t]) for t in topic_keywords if t in df_map],
        key=lambda x: (-x[1], x[0]),
    )[:20]

    if not HAS_PLOTLY:
        return dict(vc=vc, hist=hist, edges=edges, top_terms=top_terms, fig_src=None, fig_len=None, fig_terms=None)

    fig_src = go.Figure(
        go.Bar(
            x=list(vc.index),
            y=list(vc.values),
            marker_color=(["#8B151E", "#194D46", "#A61C27"] * 3)[: len(vc)],
            text=[f"{int(v)}" for v in vc.values],
            textposition="outside",
            textfont=dict(family="Poppins", size=12, color="#1E120F"),
        )
    )
    fig_src.update_layout(
        yaxis=dict(
            title="Jumlah Artikel",
            range=[0, max(vc.values, default=1) * 1.18],
            gridcolor="#E8DDD0",
            tickfont=dict(color="#1E120F"),
            title_font=dict(color="#1E120F"),
        ),
        xaxis=dict(tickfont=dict(color="#1E120F", size=12)),
        plot_bgcolor="#FFFFFF",
        paper_bgcolor="#FAF6F0",
        font=dict(family="Poppins", color="#1E120F"),
        margin=dict(l=20, r=20, t=24, b=20),
        height=310,
    )

    fig_len = go.Figure(go.Bar(x=bin_labels, y=list(hist), marker_color="#194D46"))
    fig_len.update_layout(
        yaxis=dict(
            title="Jumlah Dokumen",
            gridcolor="#E8DDD0",
            tickfont=dict(color="#1E120F"),
            title_font=dict(color="#1E120F"),
        ),
        xaxis=dict(
            title="Rentang Jumlah Kata",
            tickangle=-35,
            tickfont=dict(color="#1E120F", size=10),
            title_font=dict(color="#1E120F"),
        ),
        plot_bgcolor="#FFFFFF",
        paper_bgcolor="#FAF6F0",
        font=dict(family="Poppins", color="#1E120F"),
        margin=dict(l=20, r=20, t=24, b=40),
        height=310,
    )

    rev_terms = list(reversed(top_terms))
    fig_terms = go.Figure(
        go.Bar(
            x=[freq for _, freq in rev_terms],
            y=[term for term, _ in rev_terms],
            orientation="h",
            marker_color="#8B151E",
            text=[f"{freq}" for _, freq in rev_terms],
            textposition="outside",
            textfont=dict(family="Poppins", size=11, color="#1E120F"),
        )
    )
    fig_terms.update_layout(
        xaxis=dict(
            title="Document Frequency (Jumlah Dokumen)",
            range=[0, max((f for _, f in rev_terms), default=1) * 1.12],
            gridcolor="#E8DDD0",
            tickfont=dict(color="#1E120F"),
            title_font=dict(color="#1E120F"),
        ),
        yaxis=dict(tickfont=dict(color="#1E120F", size=12)),
        plot_bgcolor="#FFFFFF",
        paper_bgcolor="#FAF6F0",
        font=dict(family="Poppins", color="#1E120F"),
        margin=dict(l=20, r=40, t=20, b=30),
        height=480,
    )

    return dict(vc=vc, hist=hist, edges=edges, top_terms=top_terms, fig_src=fig_src, fig_len=fig_len, fig_terms=fig_terms)


# ==============================================================================
# 8. SIDEBAR KONTROL
# ==============================================================================
ev, cfg = R["ev"], R["cfg"]
all_src = sorted(R["meta_df"]["sumber"].unique().tolist())

with st.sidebar:
    render_html(
        """
        <div class="sb-header-card">
            <div class="sb-kicker">Panel Kendali Sistem</div>
            <div class="sb-title">Kalibrasi Pencarian</div>
            <p class="sb-desc">Sesuaikan jumlah hasil, sumber korpus, serta parameter pembobotan Okapi BM25.</p>
        </div>
        """
    )
    top_k = st.slider("Jumlah Dokumen Ditampilkan (Top-K)", 3, 20, 8)
    srcs = st.multiselect("Sumber Portal Korpus", all_src, default=all_src)

    st.markdown("---")
    st.markdown("**Parameter Model Okapi BM25**")
    k1 = st.slider("Saturasi Frekuensi Term (k1)", 0.5, 3.0, float(cfg.get("k1", 1.5)), 0.1)
    b = st.slider("Normalisasi Panjang Dokumen (b)", 0.0, 1.0, float(cfg.get("b", 0.75)), 0.05)

    st.markdown("---")
    st.markdown("**Statistik Indeks Terpasang**")
    render_html(
        f"""
        <div class="sb-stat-grid">
            <div class="sb-stat-box">
                <div class="val">{len(R['docs'])}</div>
                <div class="lbl">Dokumen Artikel</div>
            </div>
            <div class="sb-stat-box">
                <div class="val">{len(R['idx']['postings']):,}</div>
                <div class="lbl">Term Dasar</div>
            </div>
            <div class="sb-stat-box">
                <div class="val">{R['idx']['avgdl']:.1f}</div>
                <div class="lbl">Rata-rata Token</div>
            </div>
            <div class="sb-stat-box">
                <div class="val">{len(all_src)}</div>
                <div class="lbl">Sumber Web</div>
            </div>
        </div>
        """
    )


# ==============================================================================
# 9. HERO BANNER
# ==============================================================================
gunungan_svg = (
    '<svg viewBox="0 0 120 140" width="84" height="98" xmlns="http://www.w3.org/2000/svg">'
    '<path d="M60 6 C72 28, 98 54, 106 94 C109 110, 96 126, 60 126 C24 126, 11 110, 14 94 C22 54, 48 28, 60 6 Z" '
    'fill="none" stroke="#FFFFFF" stroke-width="2.4" stroke-opacity="0.95"/>'
    '<path d="M60 16 C69 34, 90 56, 96 90 C98 103, 88 116, 60 116 C32 116, 22 103, 24 90 C30 56, 51 34, 60 16 Z" '
    'fill="rgba(255,255,255,0.10)" stroke="#FFFFFF" stroke-width="1.2" stroke-dasharray="3 2"/>'
    '<line x1="60" y1="26" x2="60" y2="124" stroke="#FFFFFF" stroke-width="2"/>'
    '<path d="M60 46 Q42 38 36 52 M60 46 Q78 38 84 52 M60 66 Q36 58 28 74 M60 66 Q84 58 92 74 M60 86 Q34 80 26 96 M60 86 Q86 80 94 96" '
    'fill="none" stroke="#FFFFFF" stroke-width="1.6" stroke-linecap="round"/>'
    '<circle cx="60" cy="66" r="6" fill="#8B151E" stroke="#FFFFFF" stroke-width="1.8"/>'
    '<rect x="44" y="122" width="32" height="8" rx="3" fill="#FFFFFF" fill-opacity="0.95"/>'
    '</svg>'
)

render_html(
    f"""
<div class="hero-banner">
<div class="hero-inner">
<div>
<div class="hero-tag">Vertical Search Engine &middot; Khazanah Budaya &amp; Sejarah Indonesia</div>
<h1>Nusantara Kisah</h1>
<p>Mesin pencari temu-kembali informasi artikel budaya, sejarah kerajaan, dan cerita rakyat Indonesia. Bandingkan pemeringkatan <strong>TF-IDF (Vector Space Model)</strong> dan <strong>Okapi BM25</strong> secara berdampingan.</p>
<div class="hero-pills">
<span class="hero-pill"><strong>{len(R['docs'])}</strong> Dokumen Terindeks</span>
<span class="hero-pill"><strong>{len(R['idx']['postings']):,}</strong> Kata Dasar Unik</span>
<span class="hero-pill"><strong>{len(all_src)}</strong> Portal Sumber</span>
<span class="hero-pill">Stemming <strong>Sastrawi</strong></span>
</div>
</div>
<div class="hero-emblem-box">{gunungan_svg}</div>
</div>
</div>
"""
)


# ==============================================================================
# 10. NAVIGASI TAB UTAMA
# ==============================================================================
tab_search, tab_eval, tab_corpus, tab_about = st.tabs([
    "Pencarian Side-by-Side",
    "Evaluasi & Perbandingan Metrik",
    "Eksplorasi Korpus",
    "Metodologi & Arsitektur",
])

EXAMPLES = [
    "legenda asal usul danau",
    "kerajaan majapahit gajah mada",
    "makna filosofi batik",
    "perang melawan belanda kemerdekaan",
    "kesultanan islam di nusantara",
    "wayang kulit dalang",
]


def set_query(val: str):
    st.session_state["query_input"] = val


# ------------------------------------------------------------------------------
# TAB 1: PENCARIAN SIDE-BY-SIDE (INSTAN < 5 MS)
# ------------------------------------------------------------------------------
with tab_search:
    with st.form("search_form", clear_on_submit=False):
        c_in, c_btn = st.columns([6, 1], gap="medium")
        c_in.text_input(
            "Kata kunci pencarian",
            key="query_input",
            placeholder="Ketik kata kunci pencarian (contoh: legenda asal usul danau, kerajaan majapahit, filosofi batik)...",
            label_visibility="collapsed",
        )
        c_btn.form_submit_button("Telusuri", use_container_width=True)

    st.caption("Contoh kueri uji cepat (klik untuk langsung menjalankan perbandingan):")
    for row_idx in range(0, len(EXAMPLES), 3):
        row_cols = st.columns(3, gap="small")
        for col, ex_text in zip(row_cols, EXAMPLES[row_idx : row_idx + 3]):
            col.button(ex_text, key=f"btn_{ex_text}", on_click=set_query, args=(ex_text,), use_container_width=True)

    query = st.session_state.get("query_input", "").strip()
    if not query:
        render_html(
            """
            <div class="empty-state">
                <h4>Siap Menelusuri Korpus Budaya Nusantara</h4>
                <p>Masukkan kueri pada kolom pencarian atau pilih salah satu kueri uji di atas untuk melihat perbandingan peringkat TF-IDF dan Okapi BM25.</p>
            </div>
            """
        )
    elif not srcs:
        st.warning("Pilih minimal satu sumber portal korpus pada panel kiri.")
    else:
        q_terms, q_raw, out = run_comparison_cached(query, top_k, k1, b, tuple(sorted(srcs)))
        (res_tfidf, t_tfidf), (res_bm25, t_bm25) = out["tfidf"], out["bm25"]

        tokens_html = (
            "".join(f'<span class="token-chip">{H.escape(t)}</span>' for t in q_terms)
            if q_terms
            else '<span class="badge">Tidak ada token valid setelah stopword removal</span>'
        )
        render_html(f'<div class="token-bar"><strong>Token Hasil Preprocessing (Sastrawi):</strong> {tokens_html}</div>')

        ids_a = [d for d, _ in res_tfidf]
        ids_b = [d for d, _ in res_bm25]
        inter = len(set(ids_a) & set(ids_b))
        union = len(set(ids_a) | set(ids_b)) or 1
        if ids_a[:1] == ids_b[:1] and ids_a:
            top1_title = "Artikel Sama"
            top1_desc = "Juara #1 TF-IDF & BM25 sama"
        else:
            top1_title = "Beda Artikel"
            top1_desc = "Juara #1 TF-IDF & BM25 berbeda"

        render_html(
            f"""
            <div class="kpi-strip">
                <div class="kpi-card">
                    <div class="k-label">Hasil Sama (Top-{top_k})</div>
                    <div class="k-val">{inter} dari {top_k}</div>
                    <div class="k-sub">Artikel muncul di kedua kolom</div>
                </div>
                <div class="kpi-card jade-top">
                    <div class="k-label">Kemiripan Hasil (Jaccard)</div>
                    <div class="k-val">{inter / union:.2f}</div>
                    <div class="k-sub">Skala 0 (beda) hingga 1 (sama)</div>
                </div>
                <div class="kpi-card">
                    <div class="k-label">Juara Peringkat #1</div>
                    <div class="k-val">{top1_title}</div>
                    <div class="k-sub">{top1_desc}</div>
                </div>
                <div class="kpi-card jade-top">
                    <div class="k-label">Waktu Pencarian</div>
                    <div class="k-val">{t_tfidf:.1f} | {t_bm25:.1f} ms</div>
                    <div class="k-sub">TF-IDF vs Okapi BM25</div>
                </div>
            </div>
            """
        )

        col_left, col_right = st.columns(2, gap="large")
        pos_a = {d: i + 1 for i, d in enumerate(ids_a)}
        pos_b = {d: i + 1 for i, d in enumerate(ids_b)}

        with col_left:
            render_html(
                f"""
                <div class="algo-header-red">
                  <div>
                    <h3>TF-IDF &middot; Cosine Similarity</h3>
                    <small>Vector Space Model (Pembobotan Sublinear &amp; Normalisasi L2)</small>
                  </div>
                  <span class="algo-latency">{t_tfidf:.2f} ms</span>
                </div>
                """
            )
            if res_tfidf:
                render_html(
                    "".join(
                        render_doc_card(i + 1, d, s, q_terms, q_raw, pos_b.get(d), "side-red")
                        for i, (d, s) in enumerate(res_tfidf)
                    )
                )
            else:
                render_html('<div class="empty-state"><p>Tidak ada dokumen yang cocok pada TF-IDF.</p></div>')

        with col_right:
            render_html(
                f"""
                <div class="algo-header-jade">
                  <div>
                    <h3>Okapi BM25 &middot; Probabilistik</h3>
                    <small>Parameter k1 = {k1:.1f} &middot; b = {b:.2f}</small>
                  </div>
                  <span class="algo-latency">{t_bm25:.2f} ms</span>
                </div>
                """
            )
            if res_bm25:
                render_html(
                    "".join(
                        render_doc_card(i + 1, d, s, q_terms, q_raw, pos_a.get(d), "side-jade")
                        for i, (d, s) in enumerate(res_bm25)
                    )
                )
            else:
                render_html('<div class="empty-state"><p>Tidak ada dokumen yang cocok pada Okapi BM25.</p></div>')


# ------------------------------------------------------------------------------
# TAB 2: EVALUASI & PERBANDINGAN METRIK (ARTEFAK DI-CACHE)
# ------------------------------------------------------------------------------
with tab_eval:
    eval_art = build_eval_artifacts()
    if eval_art is None:
        st.info("File `eval_results.json` belum ditemukan. Jalankan sel evaluasi dan ekspor artefak di notebook.")
    else:
        render_html(eval_art["kpi_html"])
        section_header(
            "Tabel Rekapitulasi Perbandingan Metrik",
            f"{eval_art['mode_str']} · {eval_art['n_queries']} Kueri Benchmark",
        )
        render_html(eval_art["summary_table_html"])

        section_header("Visualisasi Komparasi Skor Evaluasi", "Perbandingan langsung seluruh metrik evaluasi")
        if eval_art["fig_eval"] is not None:
            st.plotly_chart(eval_art["fig_eval"], use_container_width=True)
        else:
            st.bar_chart(eval_art["summ"].T, color=["#194D46", "#8B151E"], height=340)

        if eval_art["pq_table_html"] is not None:
            section_header("Rincian Performa per Kueri Uji", "Perbandingan Average Precision (AP) dan nDCG@10 untuk setiap kueri")
            render_html(eval_art["pq_table_html"])

        if eval_art["grid_table_html"] is not None:
            section_header("Matriks Sensitivitas Parameter Okapi BM25", "Nilai MAP pada variasi parameter k1 (baris) dan b (kolom)")
            render_html(eval_art["grid_table_html"])


# ------------------------------------------------------------------------------
# TAB 3: EKSPLORASI KORPUS (GRAFIK DI-CACHE + TABEL KATALOG RINGAN)
# ------------------------------------------------------------------------------
with tab_corpus:
    c_art = build_corpus_charts()
    c1, c2 = st.columns(2, gap="large")
    with c1:
        section_header("Distribusi Dokumen per Sumber", "Proporsi korpus dari 3 portal web")
        if c_art["fig_src"] is not None:
            st.plotly_chart(c_art["fig_src"], use_container_width=True)
        else:
            st.bar_chart(c_art["vc"], color="#8B151E", height=290)

    with c2:
        section_header("Distribusi Panjang Dokumen", "Jumlah kata per artikel (maks. 3.000)")
        if c_art["fig_len"] is not None:
            st.plotly_chart(c_art["fig_len"], use_container_width=True)
        else:
            st.bar_chart(
                pd.DataFrame({"Jumlah Dokumen": c_art["hist"]}, index=[int(e) for e in c_art["edges"][:-1]]),
                color="#194D46",
                height=290,
            )

    section_header("20 Kata Kunci Topik Budaya, Sejarah & Cerita Rakyat", "Frekuensi dokumen (Document Frequency) pada indeks")
    if c_art["fig_terms"] is not None:
        st.plotly_chart(c_art["fig_terms"], use_container_width=True)
    else:
        st.bar_chart(
            pd.DataFrame(c_art["top_terms"], columns=["Term", "Document Frequency"]).set_index("Term"),
            color="#A61C27",
            height=300,
        )

    section_header("Katalog Dokumen Korpus", "Telusuri daftar artikel berdasarkan kategori, sumber portal, atau judul")
    meta_df = R["meta_df"]
    all_cats = sorted(meta_df["kategori"].unique().tolist())
    cat_options = ["Semua Kategori"] + [CAT_LABEL.get(c, c) for c in all_cats]
    label_to_cat = {CAT_LABEL.get(c, c): c for c in all_cats}

    f_col1, f_col2, f_col3, f_col4 = st.columns([1.8, 1.8, 2.8, 1], gap="medium")
    sel_cat = f_col1.selectbox("Filter Kategori", cat_options)
    sel_src = f_col2.selectbox("Filter Sumber Artikel", ["Semua Sumber"] + all_src)
    search_title = f_col3.text_input("Cari Judul Artikel", placeholder="Ketik kata pada judul artikel...")

    view_df = meta_df
    if sel_cat != "Semua Kategori":
        view_df = view_df[view_df["kategori"] == label_to_cat[sel_cat]]
    if sel_src != "Semua Sumber":
        view_df = view_df[view_df["sumber"] == sel_src]
    if search_title.strip():
        view_df = view_df[view_df["title"].str.contains(search_title.strip(), case=False, na=False)]

    per_page = 12
    total_rows = len(view_df)
    total_pages = max(1, math.ceil(total_rows / per_page))
    page_num = f_col4.number_input(
        "Halaman",
        min_value=1,
        max_value=total_pages,
        value=1,
        step=1,
        key=f"cat_page_{sel_cat}_{sel_src}_{search_title.strip()}",
    )

    start_i = (page_num - 1) * per_page
    page_df = view_df.iloc[start_i : start_i + per_page]

    st.caption(f"Menampilkan {len(page_df)} dari {total_rows} dokumen (Halaman {page_num} dari {total_pages})")

    cat_rows = []
    for _, row in page_df.iterrows():
        k_raw = str(row["kategori"])
        k_lbl = CAT_LABEL.get(k_raw, k_raw)
        cat_rows.append(
            f"<tr>"
            f'<td class="center"><strong>{H.escape(str(row["id"]))}</strong></td>'
            f'<td><a class="tbl-link" href="{H.escape(str(row["url"]))}" target="_blank">{H.escape(str(row["title"]))}</a></td>'
            f'<td><span class="badge cat-{H.escape(k_raw)}">{H.escape(str(k_lbl))}</span></td>'
            f"<td>{H.escape(str(row['sumber']))}</td>"
            f'<td class="num">{int(row["n_words"]):,} kata</td>'
            f"</tr>"
        )

    render_html(
        f"""
        <div class="nusantara-table-wrap">
          <table class="nusantara-table">
            <thead>
              <tr>
                <th class="center">ID</th>
                <th>Judul Artikel Budaya &amp; Sejarah</th>
                <th>Kategori</th>
                <th>Sumber Portal</th>
                <th class="num">Panjang Teks</th>
              </tr>
            </thead>
            <tbody>
              {"".join(cat_rows) if cat_rows else '<tr><td colspan="5" class="center">Tidak ada dokumen yang sesuai filter.</td></tr>'}
            </tbody>
          </table>
        </div>
        """
    )


# ------------------------------------------------------------------------------
# TAB 4: METODOLOGI & ARSITEKTUR SISTEM
# ------------------------------------------------------------------------------
with tab_about:
    section_header("Arsitektur Vertical Search Engine Nusantara Kisah", "Lima tahapan utama pembangunan sistem temu-kembali informasi")
    render_html(
        """
        <div class="method-grid">
            <div class="method-card">
                <div class="step-num">Tahap 01 &middot; Crawling</div>
                <h4>Pengumpulan Korpus Vertikal</h4>
                <p>Mengumpulkan 500 dokumen artikel berbahasa Indonesia bertema budaya, sejarah, dan cerita rakyat dari Idsejarah, Indonesia Kaya, dan Narasi Rakyat (1 halaman web = 1 dokumen).</p>
            </div>
            <div class="method-card">
                <div class="step-num">Tahap 02 &middot; Preprocessing</div>
                <h4>Pembersihan &amp; Stemming Sastrawi</h4>
                <p>Melakukan case-folding, pembersihan tag HTML/URL, tokenisasi, penghapusan stopwords Bahasa Indonesia, dan pemotongan imbuhan kata dasar menggunakan algoritma Sastrawi.</p>
            </div>
            <div class="method-card">
                <div class="step-num">Tahap 03 &middot; Indexing</div>
                <h4>Struktur Data Inverted Index</h4>
                <p>Membangun pemetaan term ke daftar dokumen beserta frekuensi kemunculan (tf), document frequency (df), panjang dokumen, dan norma vektor L2 untuk pencarian cepat.</p>
            </div>
            <div class="method-card">
                <div class="step-num">Tahap 04 &middot; Retrieval</div>
                <h4>TF-IDF (VSM) vs Okapi BM25</h4>
                <p>Membandingkan model ruang vektor TF-IDF dengan normalisasi kosinus terhadap model probabilistik Okapi BM25 yang mengatur saturasi frekuensi (k1) dan panjang dokumen (b).</p>
            </div>
            <div class="method-card">
                <div class="step-num">Tahap 05 &middot; Evaluasi</div>
                <h4>Benchmark &amp; Pengujian Metrik</h4>
                <p>Mengukur akurasi pemeringkatan menggunakan metrik P@5, P@10, R@10, F1@10, MAP, nDCG@10, dan MRR terhadap ground truth relevansi kueri uji.</p>
            </div>
        </div>
        """
    )