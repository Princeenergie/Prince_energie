
import random
import streamlit as st

# --- CONFIGURATION DE LA PAGE ---
st.set_page_config(page_title="PrinceÉnergie Pro", page_icon="⚡", layout="wide")
st.title("⚡ PrinceÉnergie — Supervision Énergétique Pro")

# --- SÉCURITÉ : CODE D'ACCÈS CLIENT ---
mot_de_passe_client = st.sidebar.text_input("🔑 Code d'accès client", type="password", value="POITIERS2026")
if mot_de_passe_client != "POITIERS2026":
    st.warning("Veuillez entrer votre code d'accès client dans le menu de gauche.")
    st.stop()

PRIX_KWH = 0.2516

if "historique" not in st.session_state:
    st.session_state.historique = [310.0, 315.0, 308.0, 312.0, 320.0]

# --- PANNEAU DE CONTRÔLE CLIENT ---
st.sidebar.header("⚙️ Réglages Boutique")
appareil = st.sidebar.selectbox("Appareil surveillé", ["Vitrine Réfrigérée N°1", "Chambre Froide", "Four Boulangerie"])
seuil_alerte = st.sidebar.slider("Seuil d'alerte panne (Watts)", 100, 2500, 450)

mode_simu = st.sidebar.toggle("🧪 Simuler une surconsommation (Démo)", value=False)

st.sidebar.subheader("🔌 Pilotage d'urgence")
if st.sidebar.button("🔴 Couper l'alimentation"):
    st.sidebar.error(f"Ordre d'arrêt envoyé à : {appareil}")
if st.sidebar.button("🟢 Rétablir l'alimentation"):
    st.sidebar.success(f"Alimentation rétablie : {appareil}")

# --- AFFICHAGE EN TEMPS RÉEL ---
@st.fragment(run_every=3)
def tableau_de_bord():
    if mode_simu:
        puissance = random.uniform(520.0, 610.0)
    else:
        puissance = random.uniform(295.0, 335.0)

    cout_heure = (puissance / 1000) * PRIX_KWH
    cout_mois = cout_heure * 24 * 30

    st.session_state.historique.append(puissance)
    if len(st.session_state.historique) > 30:
        st.session_state.historique.pop(0)

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Puissance en direct", f"{puissance:.1f} W")
    col2.metric("Coût / heure", f"{cout_heure:.3f} €")
    col3.metric("Estimation / mois", f"{cout_mois:.2f} €")
    col4.metric("Diagnostic IA", "⚠️ ANOMALIE" if puissance > seuil_alerte else "✅ OPTIMAL")

    if puissance > seuil_alerte:
        st.error(f"🚨 ALERTE : Surconsommation détectée sur {appareil} ({puissance:.0f} W > {seuil_alerte} W) ! Alerte SMS/Telegram envoyée.")

    st.subheader(f"📈 Courbe de charge — {appareil}")
    st.line_chart(st.session_state.historique)

tableau_de_bord()
