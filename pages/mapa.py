import streamlit as st
import plotly.express as px
import pandas as pd
from data_loader import get_cleaned_weather_data

st.set_page_config(layout="wide")

st.title("Analiza przestrzenna")

df_raw = get_cleaned_weather_data()

if df_raw.empty:
    st.error("Brak danych.")
else:
    wybrana_zakladka = st.radio(
        "Widok mapy",
        options=["Średnie temperatury", "Komfort termiczny"],
        horizontal=True,
        label_visibility="collapsed"
    )

    st.markdown("---")

    available_dates = sorted(df_raw["data"].unique())

    st.sidebar.header("Filtry mapy")

    if wybrana_zakladka == "Średnie temperatury":
        start_date, end_date = st.sidebar.select_slider(
            "Zakres dat",
            options=available_dates,
            value=(available_dates[0], available_dates[-1]),
            key="auto_slider_srednia"
        )
        pora_doby = st.sidebar.radio(
            "Pora doby",
            options=["Cała doba", "Dzień (6:00 - 18:00)", "Noc (19:00 - 5:00)"],
            key="auto_radio_srednia"
        )

        df_filtered_1 = df_raw[df_raw["data"].between(start_date, end_date)]
        if pora_doby == "Dzień (6:00 - 18:00)":
            df_filtered_1 = df_filtered_1[df_filtered_1["godzina"].between(6, 18)]
        elif pora_doby == "Noc (19:00 - 5:00)":
            df_filtered_1 = df_filtered_1[(df_filtered_1["godzina"] >= 19) | (df_filtered_1["godzina"] <= 5)]

        if df_filtered_1.empty:
            st.warning("Brak danych dla wybranych filtrów czasu.")
        else:
            df_map_data = df_filtered_1.groupby(["miasto", "szerokosc_geogr", "dlugosc_geogr"], as_index=False)["temperatura"].mean()
            df_map_data.columns = ["Miasto", "Szerokość", "Długość", "Średnia temperatura (°C)"]
            
            okres_str = f"od {start_date} do {end_date}" if start_date != end_date else f"dnia {start_date}"
            st.subheader(f"Średnia temperatura {okres_str}")

            fig_map = px.scatter_mapbox(
                df_map_data,
                lat="Szerokość",
                lon="Długość",
                hover_name="Miasto",
                hover_data={"Średnia temperatura (°C)": ":.1f", "Szerokość": False, "Długość": False},
                color="Średnia temperatura (°C)",
                size="Średnia temperatura (°C)",
                color_continuous_scale="Thermal",
                size_max=18,
                zoom=5.0,
                mapbox_style="open-street-map",
                height=550
            )
            st.plotly_chart(fig_map, use_container_width=True)
            
            st.write("Wartości liczbowe")
            st.dataframe(df_map_data.set_index("Miasto"), use_container_width=True)

    else:
        wybrany_dzien = st.sidebar.select_slider(
            "Dzień",
            options=available_dates,
            value=available_dates[-1],
            key="auto_slider_komfort_dzien"
        )
        wybrana_godzina = st.sidebar.slider(
            "Godzina", 
            min_value=0, 
            max_value=23, 
            value=12, 
            format="%d:00",
            key="auto_slider_komfort_godzina"
        )

        df_komfort_map = df_raw[(df_raw["data"] == wybrany_dzien) & (df_raw["godzina"] == wybrana_godzina)].copy()

        if df_komfort_map.empty:
            st.warning("Brak odczytów dla wybranego punktu w czasie.")
        else:
            df_komfort_map["komfort_termiczny"] = df_komfort_map["komfort_termiczny"].astype(str)
            
            kolory_komfortu = {
                "Zimno": "#1f77b4",
                "Chłodno": "#aec7e8",
                "Ciepło": "#ff7f0e",
                "Gorąco": "#d62728"
            }

            st.subheader(f"Komfort termiczny {wybrany_dzien}, {wybrana_godzina}:00")

            fig_komfort = px.scatter_mapbox(
                df_komfort_map,
                lat="szerokosc_geogr",
                lon="dlugosc_geogr",
                hover_name="miasto",
                hover_data={
                    "temperatura": ":.1f °C", 
                    "komfort_termiczny": True,
                    "wilgotnosc": ":.0f %",
                    "szerokosc_geogr": False,
                    "dlugosc_geogr": False
                },
                color="komfort_termiczny",
                color_discrete_map=kolory_komfortu,
                category_orders={"komfort_termiczny": ["Zimno", "Chłodno", "Ciepło", "Gorąco"]},
                zoom=5.0,
                mapbox_style="open-street-map",
                height=550
            )
            
            fig_komfort.update_traces(marker=dict(size=18))
            st.plotly_chart(fig_komfort, use_container_width=True)
            
            st.write("Szczegóły stacji")
            st.dataframe(
                df_komfort_map[["miasto", "temperatura", "komfort_termiczny", "wilgotnosc", "predkosc_wiatru"]].set_index("miasto"),
                use_container_width=True
            )