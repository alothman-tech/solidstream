import streamlit as st
import pandas as pd
import requests
import random


# --- 1. FUNCTIES ---
def get_weather():
    """Haalt live weerdata op via API."""
    try:
        # We halen data op voor Nederland (Utrecht/Amsterdam regio)
        url = "https://api.open-meteo.com/v1/forecast?latitude=52.37&longitude=4.89&current_weather=true"
        r = requests.get(url, timeout=2).json()
        temp = r['current_weather']['temperature']
        return f"{temp}°C"
    except:
        return "OFFLINE"


# --- 2. CONFIGURATIE & STYLE ---
st.set_page_config(page_title="NEXUS ULTIMATE", layout="wide")

st.markdown("""
<style>
    .stApp { background-color: #0E1117; color: #00FFC8; }
    .stButton>button { border: 1px solid #00FFC8; background-color: #1A1C23; color: #00FFC8; width: 100%; }
</style>
""", unsafe_allow_html=True)

# Initialiseer geheugen (Session State)
if "xp" not in st.session_state:
    st.session_state.update({
        "xp": 0,
        "target_num": random.randint(1, 100),
        "snake_pos": {"x": 10, "y": 10},
        "snake_len": 3
    })

# --- 3. HEADER HUD ---
st.title("📡 NEXUS MULTI-SYSTEM v2.0")
col_a, col_b, col_c = st.columns(3)
col_a.metric("🌡️ LIVE TEMP", get_weather())
col_b.metric("⭐ TOTAL XP", st.session_state.xp)
col_c.metric("🐍 SNAKE SIZE", st.session_state.snake_len)

st.divider()

# --- 4. DE DRIE MODULES ---
tab1, tab2, tab3 = st.tabs(["🐍 SNAKE CONTROL", "🔢 DECRYPTOR (1-100)", "☁️ WEATHER APP"])

# GAME 1: SNAKE CONTROL
with tab1:
    st.subheader("Tactical Snake Movement")
    st.write(f"Huidige Positie: **X: {st.session_state.snake_pos['x']} | Y: {st.session_state.snake_pos['y']}**")

    # Knoppen voor beweging
    up, down, left, right = st.columns(4)
    if up.button("🔼 OMHOOG"): st.session_state.snake_pos['y'] -= 1
    if down.button("🔽 OMLAAG"): st.session_state.snake_pos['y'] += 1
    if left.button("◀️ LINKS"): st.session_state.snake_pos['x'] -= 1
    if right.button("▶️ RECHTS"): st.session_state.snake_pos['x'] += 1

    if st.button("🍎 EET ENERGIE (+1 Lengte)"):
        st.session_state.snake_len += 1
        st.session_state.xp += 100
        st.toast("Slang is gegroeid!")
        st.rerun()

# GAME 2: RANDOM GETAL (DECRYPTOR)
with tab2:
    st.subheader("Kraak de Code")
    st.write("Raad het getal tussen 1 en 100 voor een XP-boost!")

    guess = st.number_input("Voer getal in:", 1, 100, 50)
    if st.button("🔓 CONTROLEER CODE"):
        if guess == st.session_state.target_num:
            st.balloons()
            st.success(f"GEFELICITEERD! Code {st.session_state.target_num} was correct!")
            st.session_state.xp += 1000
            st.session_state.target_num = random.randint(1, 100)  # Nieuw getal
        elif guess < st.session_state.target_num:
            st.warning("HOGER! Probeer het opnieuw.")
        else:
            st.warning("LAGER! Probeer het opnieuw.")

# MODULE 3: WEATHER APP
with tab3:
    st.subheader("Sateliet Weerstation")
    st.info("Deze module haalt live data op van de Open-Meteo satellieten.")
    current_temp = get_weather()
    st.write(f"De gemeten temperatuur in jouw sector is: **{current_temp}**")

    if st.button("🔄 VERVERS DATA"):
        st.rerun()

# --- 5. SYSTEEM RESET ---
st.divider()
if st.sidebar.button("⚠️ RESET SYSTEEM"):
    st.session_state.clear()
    st.rerun()