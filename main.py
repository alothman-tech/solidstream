import streamlit as st
import pandas as pd
import numpy as np
import requests

# --- CONFIGURATIE ---
# Jouw specifieke Pico IP-adres
PICO_IP = "192.168.1.242"

st.set_page_config(page_title="Steam Nexus Dashboard", layout="wide")


def send_to_pico(x, y):
    """Verstuurt coördinaten via de URL naar de Pico W."""
    try:
        url = f"http://{PICO_IP}/update?x={int(x)}&y={int(y)}"
        requests.get(url, timeout=0.5)
        return True
    except:
        return False


# --- INTERFACE ---
st.title("🎮 Hardware Control Panel")
st.write(f"Verbonden met Pico op: `{PICO_IP}`")

if 'pos' not in st.session_state:
    st.session_state.pos = [4, 4]  # Startpositie in het midden

col1, col2 = st.columns([2, 1])

with col1:
    # Teken de 8x8 matrix visueel in de browser
    grid = np.zeros((8, 8))
    grid[st.session_state.pos[0], st.session_state.pos[1]] = 1
    st.table(pd.DataFrame(grid).astype(int).style.map(
        lambda v: 'background-color: #2ecc71; color: #2ecc71' if v == 1 else 'color: #f0f2f6'))

with col2:
    st.subheader("Matrix Besturing")
    up = st.button("⬆️ Omhoog")
    down = st.button("⬇️ Omlaag")
    left = st.button("⬅️ Links")
    right = st.button("➡️ Rechts")

    # Update positie op basis van knopdruk
    if up: st.session_state.pos[0] = max(0, st.session_state.pos[0] - 1)
    if down: st.session_state.pos[0] = min(7, st.session_state.pos[0] + 1)
    if left: st.session_state.pos[1] = max(0, st.session_state.pos[1] - 1)
    if right: st.session_state.pos[1] = min(7, st.session_state.pos[1] + 1)

    # Verstuur de data direct naar de Pico
    success = send_to_pico(st.session_state.pos[1], st.session_state.pos[0])

    if success:
        st.success(f"Signaal verzonden! X={st.session_state.pos[1]}, Y={st.session_state.pos[0]}")
    else:
        st.error("Pico niet bereikbaar. Check WiFi!")

