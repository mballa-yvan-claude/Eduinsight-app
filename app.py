import streamlit as st
import json
import os
import datetime
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots

# ─────────────────────────────────────────────
# CONFIG PAGE
# ─────────────────────────────────────────────
st.set_page_config(
    page_title="EduInsight – Diagnostic Étudiant",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ─────────────────────────────────────────────
# CSS PERSONNALISÉ
# ─────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Mono:wght@400;700&family=DM+Sans:wght@300;400;500;600&display=swap');

html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
}

/* Fond sombre étoilé */
.stApp {
    background: radial-gradient(ellipse at 20% 50%, #0a1628 0%, #000510 60%, #020814 100%);
    color: #e0eaff;
}

/* Sidebar */
section[data-testid="stSidebar"] {
    background: rgba(0, 10, 30, 0.95) !important;
    border-right: 1px solid rgba(0, 212, 255, 0.2);
}

/* Titre principal */
.main-title {
    font-family: 'Space Mono', monospace;
    font-size: 2.8rem;
    font-weight: 700;
    color: #00d4ff;
    text-shadow: 0 0 30px rgba(0,212,255,0.4);
    letter-spacing: 2px;
    margin-bottom: 0.2rem;
}

.sub-title {
    font-size: 1rem;
    color: #7090b0;
    letter-spacing: 4px;
    text-transform: uppercase;
    margin-bottom: 2rem;
}

/* Cards */
.card {
    background: rgba(255,255,255,0.04);
    border: 1px solid rgba(0,212,255,0.15);
    border-radius: 16px;
    padding: 24px;
    margin-bottom: 20px;
    backdrop-filter: blur(10px);
}

/* Compteur temps */
.time-counter {
    background: linear-gradient(135deg, rgba(0,212,255,0.15), rgba(0,100,200,0.1));
    border: 2px solid #00d4ff;
    border-radius: 12px;
    padding: 16px 24px;
    text-align: center;
    font-family: 'Space Mono', monospace;
    font-size: 1.4rem;
    color: #00d4ff;
    margin: 20px 0;
    box-shadow: 0 0 20px rgba(0,212,255,0.2);
}

.time-counter.warning {
    border-color: #ff6b35;
    color: #ff6b35;
    background: linear-gradient(135deg, rgba(255,107,53,0.15), rgba(200,50,0,0.1));
    box-shadow: 0 0 20px rgba(255,107,53,0.2);
}

/* Conseils */
.conseil-card {
    background: rgba(0, 212, 255, 0.07);
    border-left: 4px solid #00d4ff;
    border-radius: 0 12px 12px 0;
    padding: 20px 24px;
    margin: 16px 0;
    font-size: 1.05rem;
    line-height: 1.7;
    color: #d0e8ff;
}

.grade-display {
    font-family: 'Space Mono', monospace;
    font-size: 4rem;
    font-weight: 700;
    color: white;
    text-shadow: 0 0 30px #00d4ff;
    text-align: center;
    padding: 20px 0;
}

.stat-number {
    font-family: 'Space Mono', monospace;
    font-size: 2.5rem;
    color: #00d4ff;
    text-align: center;
}

.stat-label {
    font-size: 0.8rem;
    color: #7090b0;
    text-align: center;
    text-transform: uppercase;
    letter-spacing: 2px;
}

.stButton > button {
    background: transparent !important;
    border: 2px solid #00d4ff !important;
    color: #00d4ff !important;
    font-family: 'Space Mono', monospace !important;
    font-weight: 700 !important;
    letter-spacing: 2px !important;
    padding: 12px 40px !important;
    border-radius: 30px !important;
    transition: all 0.3s !important;
    width: 100% !important;
}

.conseil-card.positif { border-left-color: #00ff88; background: rgba(0, 255, 136, 0.07); color: #d0ffe8; }
.conseil-card.alerte { border-left-color: #ffcc00; background: rgba(255, 204, 0, 0.07); color: #fff8d0; }
.conseil-card.critique { border-left-color: #ff4466; background: rgba(255, 68, 102, 0.07); color: #ffd0d8; }

</style>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────
# GESTION DES STATS
# ─────────────────────────────────────────────
STATS_FILE = "eduinsight_stats.json"

def load_stats():
    if os.path.exists(STATS_FILE):
        try:
            with open(STATS_FILE, "r") as f:
                return json.load(f)
        except:
            return {"submissions": []}
    return {"submissions": []}

def save_stats(data):
    with open(STATS_FILE, "w") as f:
        json.dump(data, f, indent=2)

def add_submission(activities, note, total_minutes):
    stats = load_stats()
    entry = {
        "date": datetime.datetime.now().isoformat(),
        "note": note,
        "total_heures": round(total_minutes / 60, 2),
        "activites": {k: v["duration"] for k, v in activities.items()}
    }
    stats["submissions"].append(entry)
    save_stats(stats)

# ─────────────────────────────────────────────
# MOTEUR DE DIAGNOSTIC
# ─────────────────────────────────────────────
def generer_diagnostic(activities, note):
    conseils = []
    etude_h = activities['etude']['duration'] / 60
    sommeil_h = activities['sommeil']['duration'] / 60
    screens_h = (activities['telephone']['duration'] + activities['social']['duration'] + 
                 activities['series']['duration'] + activities['jeux']['duration']) / 60

    if etude_h == 0:
        conseils.append(("critique", "⚠️ Zéro heure d'étude. Identifie ce qui grignote ton temps et bloque au moins 1h fixe."))
    elif etude_h < 1 and note < 10:
        conseils.append(("critique", f"📉 {etude_h:.1f}h d'étude pour {note}/20 : le lien est direct. Vise au moins 1h30."))
    
    if sommeil_h < 6:
        conseils.append(("critique", f"😴 {sommeil_h:.1f}h de sommeil : ton cerveau ne peut pas mémoriser correctement. Vise 7h minimum."))
    
    if screens_h > 5:
        conseils.append(("alerte", f"📵 {screens_h:.1f}h d'écrans. C'est trop de dopamine facile qui tue ta concentration réelle."))

    if not conseils:
        conseils.append(("positif", "🌟 Ton emploi du temps semble équilibré. Garde cette discipline !"))
    return conseils

# ─────────────────────────────────────────────
# NAVIGATION & PAGES
# ─────────────────────────────────────────────
with st.sidebar:
    st.markdown('<p style="color:#00d4ff; font-family:Space Mono; font-size:1.3rem; font-weight:700;">EDUINSIGHT</p>', unsafe_allow_html=True)
    page = st.radio("Navigation", ["🏠 Accueil", "📋 Diagnostic", "📊 Statistiques"])

if page == "🏠 Accueil":
    st.markdown('<p class="main-title">EDUINSIGHT</p>', unsafe_allow_html=True)
    st.markdown('<div class="card">"Tu n\'es pas bête, tu procèdes juste mal."<br>Analyse tes habitudes pour progresser.</div>', unsafe_allow_html=True)
    if st.button("LANCER LE DIAGNOSTIC"):
        st.info("Utilise le menu à gauche pour accéder au Diagnostic.")

elif page == "📋 Diagnostic":
    st.markdown('<p class="main-title" style="font-size:2rem;">📋 TON DIAGNOSTIC</p>', unsafe_allow_html=True)
    # LIGNE CORRIGÉE ICI (Ligne 406 originale)
    st.markdown("<p style='color:#7090b0; margin-bottom:20px;'>Indique le temps passé sur chaque activité dans une journée type. Sois honnête – c'est pour toi.</p>", unsafe_allow_html=True)

    ACTIVITES = [
        ("📚", "Étude", "etude"), ("📱", "Téléphone", "telephone"),
        ("🌐", "Réseaux", "social"), ("😴", "Sommeil", "sommeil"),
        ("🏃", "Sport", "sport"), ("📺", "Séries", "series"),
        ("🎮", "Jeux", "jeux"), ("💼", "Travail", "travail")
    ]

    with st.form("diag_form"):
        inputs = {}
        cols = st.columns(2)
        for i, (emoji, label, name) in enumerate(ACTIVITES):
            with cols[i%2]:
                h = st.number_input(f"{emoji} {label} (Heures)", min_value=0, max_value=24, key=name)
                inputs[name] = {"duration": h * 60}
        
        note = st.slider("Ta dernière moyenne (/20)", 0.0, 20.0, 10.0)
        submitted = st.form_submit_button("ANALYSER")

    if submitted:
        total_m = sum(v["duration"] for v in inputs.values())
        if total_m < 18*60 or total_m > 30*60:
            st.warning(f"Total : {total_m/60:.1f}h. Ta journée doit faire entre 18h et 30h (incluant sommeil).")
        else:
            add_submission(inputs, note, total_m)
            for t, msg in generer_diagnostic(inputs, note):
                st.markdown(f'<div class="conseil-card {t}">{msg}</div>', unsafe_allow_html=True)

elif page == "📊 Statistiques":
    st.markdown('<p class="main-title" style="font-size:2rem;">📊 STATS GLOBALES</p>', unsafe_allow_html=True)
    data = load_stats()
    if data["submissions"]:
        df = pd.DataFrame(data["submissions"])
        st.metric("Nombre de diagnostics", len(df))
        st.line_chart(df["note"])
    else:
        st.write("Aucune donnée pour le moment.")
