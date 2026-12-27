
import asyncio
import requests
import streamlit as st
from tapo import ApiClient

# --- 1. TES PARAMÈTRES ---
EMAIL_TAPO = "princealexsteevecharmantmiyena@gmail.com"
MOT_DE_PASSE_TAPO = "CharmantM@2008"
IP_PRISE = "192.168.137.11"

TOKEN_TELEGRAM = "9089039064:AAEYtltNhGYW0Djd04666XAuwi4VsrLqrdU"
CHAT_ID = "9014304707"

PRIX_KWH = 0.2516

# --- 2. CONFIGURATION DE LA PAGE WEB ---
st.set_page_config(page_title="PrinceÉnergie Pro", page_icon="⚡", layout="wide")
st.title("⚡ PrinceÉnergie — Supervision Énergétique Temps Réel")

if "historique" not in st.session_state:
    st.session_state.historique = []
if "alerte_envoyee" not in st.session_state:
    st.session_state.alerte_envoyee = False

# --- 3. FONCTIONS DE COMMUNICATION ---
async def lire_prise():
    client = ApiClient(EMAIL_TAPO, MOT_DE_PASSE_TAPO)
    prise = await client.p110(IP_PRISE)
    energie = await prise.get_energy_usage()
    return energie.current_power / 1000

async def couper_prise():
    client = ApiClient(EMAIL_TAPO, MOT_DE_PASSE_TAPO)
    prise = await client.p110(IP_PRISE)
    await prise.off()

async def allumer_prise():
    client = ApiClient(EMAIL_TAPO, MOT_DE_PASSE_TAPO)
    prise = await client.p110(IP_PRISE)
    await prise.on()

def envoyer_telegram(msg):
    url = f"https://api.telegram.org/bot{TOKEN_TELEGRAM}/sendMessage"
    requests.post(url, data={"chat_id": CHAT_ID, "text": msg})

# --- 4. INTERFACE CLIENT (PANNEAU LATÉRAL) ---
st.sidebar.header("⚙️ Réglages Client")
seuil_alerte = st.sidebar.slider("Seuil d'alerte (Watts)", 100, 2500, 800)

st.sidebar.subheader("🔌 Pilotage à distance")
col_btn1, col_btn2 = st.sidebar.columns(2)
if col_btn1.button("🔴 Couper"):
    asyncio.run(couper_prise())
    st.sidebar.error("Appareil coupé !")
if col_btn2.button("🟢 Allumer"):
    asyncio.run(allumer_prise())
    st.sidebar.success("Appareil allumé !")

# --- 5. BLOC EN TEMPS RÉEL (S'ACTUALISE TOUTES LES 3 SECONDES) ---
@st.fragment(run_every=3)
def afficher_donnees():
    try:
        puissance = asyncio.run(lire_prise())
        cout_heure = (puissance / 1000) * PRIX_KWH

        st.session_state.historique.append(puissance)
        if len(st.session_state.historique) > 30:
            st.session_state.historique.pop(0)

        col1, col2, col3 = st.columns(3)
        col1.metric("Puissance en direct", f"{puissance:.1f} W")
        col2.metric("Coût estimé / heure", f"{cout_heure:.3f} €")
        col3.metric("État du seuil", "⚠️ DÉPASSÉ" if puissance > seuil_alerte else "✅ NORMAL")

        if puissance > seuil_alerte and not st.session_state.alerte_envoyee:
            envoyer_telegram(f"🚨 ALERTE SAAS : Consommation de {puissance:.0f} W détectée !")
            st.session_state.alerte_envoyee = True
        elif puissance <= seuil_alerte:
            st.session_state.alerte_envoyee = False

        st.subheader("📈 Courbe de consommation (30 dernières mesures)")
        st.line_chart(st.session_state.historique)

    except Exception as e:
        st.error(f"Erreur de connexion avec la prise ({IP_PRISE}) : {e}")

afficher_donnees()
