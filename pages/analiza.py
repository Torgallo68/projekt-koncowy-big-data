import streamlit as st
import plotly.express as px
import pandas as pd
from data_loader import get_cleaned_weather_data

st.set_page_config(page_title="Analiza danych", layout="wide")

st.title("Analiza danych pogodowych")
st.markdown("Wykresy analityczne prezentujące pełen zestaw danych historycznych.")

df_raw = get_cleaned_weather_data()

if df_raw.empty:
    st.error("Brak danych.")
else:
    st.sidebar.header("Filtry analizy")

    city_options = ["Wszystkie"] + sorted(df_raw["miasto"].unique().tolist())
    selected_city = st.sidebar.selectbox("Wybierz miasto:", options=city_options)
    
    available_dates = sorted(df_raw["data"].unique())
    start_date, end_date = st.sidebar.select_slider(
        "Wybierz zakres dat:",
        options=available_dates,
        value=(available_dates[0], available_dates[-1])
    )
    
    min_t, max_t = float(df_raw["temperatura"].min()), float(df_raw["temperatura"].max())
    selected_temp_range = st.sidebar.slider("Zakres temperatur (°C):", min_value=min_t, max_value=max_t, value=(min_t, max_t))
    
    available_periods = df_raw["pora_dnia"].unique().tolist()
    selected_periods = st.sidebar.multiselect("Pory dnia:", options=available_periods, default=available_periods)

    if selected_city == "Wszystkie":
        city_mask = pd.Series(True, index=df_raw.index)
    else:
        city_mask = df_raw["miasto"] == selected_city

    df_filtered = df_raw[
        city_mask &
        (df_raw["data"].between(start_date, end_date)) &
        (df_raw["temperatura"].between(selected_temp_range[0], selected_temp_range[1])) &
        (df_raw["pora_dnia"].isin(selected_periods))
    ]

    if df_filtered.empty:
        st.warning("Brak danych dla wybranych filtrów.")
    else:
        kpi1, kpi2, kpi3, kpi4 = st.columns(4)
        kpi1.metric("Średnia temperatura", f"{df_filtered['temperatura'].mean():.1f} °C")
        kpi2.metric("Maksymalny wiatr", f"{df_filtered['predkosc_wiatru'].max():.1f} km/h")
        kpi3.metric("Średnia wilgotność", f"{df_filtered['wilgotnosc'].mean():.1f} %")
        kpi4.metric("Suma opadów", f"{df_filtered['opady'].sum():.1f} mm")

        st.markdown("---")

        st.subheader("Przebieg temperatury w czasie")
        line_color_param = "miasto" if selected_city == "Wszystkie" else None
        
        fig_line = px.line(
            df_filtered, x="data_czas", y="temperatura", color=line_color_param,
            labels={"data_czas": "Data i godzina", "temperatura": "Temperatura (°C)", "miasto": "Miasto"},
            template="plotly_white", height=450
        )
        st.plotly_chart(fig_line, use_container_width=True)
        
        st.markdown("---")

        st.subheader("Suma opadów w podziale na dni tygodnia")
        group_cols = ["dzien_tygodnia", "miasto"] if selected_city == "Wszystkie" else ["dzien_tygodnia"]
        df_rain = df_filtered.groupby(group_cols, as_index=False)["opady"].sum()
        
        fig_bar = px.bar(
            df_rain, x="dzien_tygodnia", y="opady", 
            color="miasto" if selected_city == "Wszystkie" else "opady",
            color_continuous_scale=None if selected_city == "Wszystkie" else "Blues",
            labels={"dzien_tygodnia": "Dzień tygodnia", "opady": "Suma opadów (mm)", "miasto": "Miasto"},
            template="plotly_white", height=450
        )
        st.plotly_chart(fig_bar, use_container_width=True)
        
        st.markdown("---")

        st.subheader("Korelacja: temperatura vs wilgotność")
        fig_scatter = px.scatter(
            df_filtered, x="temperatura", y="wilgotnosc", 
            color="pora_dnia" if selected_city != "Wszystkie" else "miasto",
            labels={"temperatura": "Temperatura (°C)", "wilgotnosc": "Wilgotność (%)", "pora_dnia": "Pora dnia", "miasto": "Miasto"},
            template="plotly_white", height=500
        )
        st.plotly_chart(fig_scatter, use_container_width=True)
        
        st.markdown("---")

        st.subheader("Rozkład prędkości wiatru względem pory dnia")
        fig_box = px.box(
            df_filtered, x="pora_dnia", y="predkosc_wiatru", 
            color="pora_dnia" if selected_city != "Wszystkie" else "miasto",
            labels={"pora_dnia": "Pora dnia", "predkosc_wiatru": "Prędkość wiatru (km/h)", "miasto": "Miasto"},
            template="plotly_white", height=500
        )
        st.plotly_chart(fig_box, use_container_width=True)

        st.markdown("---")

        st.subheader("Udział komfortu termicznego")
        df_comfort_counts = df_filtered["komfort_termiczny"].value_counts().reset_index()
        df_comfort_counts.columns = ["Komfort termiczny", "Liczba odczytów"]

        kolory_komfortu = {
            "Zimno": "#1f77b4",
            "Chłodno": "#aec7e8",
            "Ciepło": "#ff7f0e",
            "Gorąco": "#d62728",
        }

        fig_pie = px.pie(
            df_comfort_counts,
            values="Liczba odczytów",
            names="Komfort termiczny",
            hole=0.4,
            color="Komfort termiczny",
            color_discrete_map=kolory_komfortu,
            template="plotly_white",
            height=450,
        )
        fig_pie.update_traces(textinfo="percent+label", textposition="inside")
        st.plotly_chart(fig_pie, use_container_width=True)

