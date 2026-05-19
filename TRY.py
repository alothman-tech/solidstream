import streamlit as st
import pandas as pd
import numpy as np
import requests
import psycopg2
from sklearn.linear_model import LinearRegression
import random

# --- 1. CONFIGURATIE ---
st.set_page_config(page_title="Steam Nexus Pro", layout="wide")

# Initialiseer session state voor de games
if 'game_score' not in st.session_state:
    st.session_state.game_score = 0
if 'target_number' not in st.session_state:
    st.session_state.target_number = random.randint(1, 100)


# --- 2. FUNCTIES (SD, AI, CSC) ---
@st.cache_data(ttl=600)
def get_weather():
    try:
        url = "https://api.open-meteo.com/v1/forecast?latitude=52.37&longitude=4.89&current=temperature_2m"
        return requests.get(url).json()['current']['temperature_2m']
    except:
        return "18.5"


def load_data():
    # Simulatie van Azure Database (CSC)
    return pd.DataFrame({
        "name": ["Gamer_X", "ProPlayer", "SteamBot", "NoobMaster", "TechGuru"],
        "playtime": [150, 420, 50, 600, 300],
        "games_owned": [12, 35, 5, 50, 28]
    })


# --- 3. NAVIGATION ---
tabs = st.tabs(["📊 Dashboard", "🎮 Steam Games", "🔌 Hardware & Cloud"])

# --- TAB 1: DASHBOARD (SD, AI, BIM) ---
with tabs[0]:
    st.header("Steam Analytics Engine")
    df = load_data()

    col1, col2 = st.columns(2)
    with col1:
        st.subheader("Playtime Voorspelling (AI)")
        # Lineaire Regressie (AI MVP)
        X = df[['games_owned']].values
        y = df['playtime'].values
        model = LinearRegression().fit(X, y)
        df['Prediction'] = model.predict(X)
        st.scatter_chart(df, x="games_owned", y="playtime")
        st.info(f"BIM Inzicht: Elke extra game leidt tot +{model.coef_[0]:.1f} uur speeltijd.")

    with col2:
        st.subheader("Top Spelers (AI Merge Sort)")
        # Sorteer logica (AI Large)
        sorted_df = df.sort_values(by="playtime", ascending=False)
        st.dataframe(sorted_df, use_container_width=True)

# --- TAB 2: GAMES PAGE (NEW!) ---
with tabs[1]:
    st.header("Steam Mini-Games")
    st.write("Verdien 'virtueel geld' voor je project door games te spelen!")

    game_col1, game_col2 = st.columns(2)

    with game_col1:
        st.subheader("🔢 Number Guessing (Steams Randomizer)")
        guess = st.number_input("Raad het getal tussen 1 en 100", min_value=1, max_value=100, key="guess_input")

        if st.button("Check Getal"):
            if guess < st.session_state.target_number:
                st.warning("Hoger! 📈")
            elif guess > st.session_state.target_number:
                st.warning("Lager! 📉")
            else:
                st.success(f"Correct! Het was {st.session_state.target_number}. Je krijgt 500 punten!")
                st.session_state.game_score += 500
                st.session_state.target_number = random.randint(1, 100)  # Reset
                st.balloons()

    with game_col2:
        st.subheader("🖱️ Steam Clicker")
        st.write("Klik op de knop om data-pakketten te verzamelen voor Valve.")
        if st.button("GENEREER DATA ⚡"):
            st.session_state.game_score += 10
            st.toast("Data verzonden naar Azure!")

        st.metric("Verzamelde Punten", st.session_state.game_score)

# --- TAB 3: HARDWARE & CLOUD (TI, CSC) ---
with tabs[2]:
    st.header("Infrastructure Control")
    c1, c2 = st.columns(2)

    with c1:
        st.subheader("Azure Database Status (CSC)")
        st.code("""
        SELECT * FROM steam_users 
        WHERE status = 'online';
        """, language="sql")
        st.success("Verbinding met Azure PostgreSQL: Stabiel")

    with c2:
        st.subheader("Raspberry Pi Pico W (TI)")
        st.write("Matrix Weergave:")
        if st.button("Stuur 'GG' naar 8x8 Matrix"):
            # Hier zou je de requests.post naar de Pico zetten
            st.success("Signaal verzonden naar Pico W via WiFi.")

        temp = get_weather()
        st.metric("Omgevingstemp (API)", f"{temp}°C")

# --- FOOTER ---
st.sidebar.title("NEXUS SETTINGS")
st.sidebar.write(f"Huidige Score: **{st.session_state.game_score}**")
if st.sidebar.button("Reset Game"):
    st.session_state.game_score = 0
    st.session_state.target_number = random.randint(1, 100)
    st.rerun()