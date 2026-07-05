import streamlit as st

st.set_page_config(page_title="Dashboard Pogodowy", layout="wide")

strona_glowna = st.Page("pages/home.py", title="Strona startowa", default=True)
strona_analiza = st.Page("pages/analiza.py", title="Panele wykresów")
strona_mapa = st.Page("pages/mapa.py", title="Mapa temperatur")

pg = st.navigation([strona_glowna, strona_analiza, strona_mapa])
pg.run()