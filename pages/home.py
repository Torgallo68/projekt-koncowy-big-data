import streamlit as st

from data_loader import get_cleaned_weather_data

st.set_page_config(
    page_title="Dashboard Pogodowy",
    page_icon="🌤️",
    layout="wide"
)

st.markdown(
    """
    <style>
    .hero {
        padding: 2rem 2rem 1.5rem;
        border-radius: 28px;
        background: linear-gradient(135deg, rgba(14, 27, 44, 0.96), rgba(33, 71, 103, 0.82));
        color: #f7fbff;
        border: 1px solid rgba(255, 255, 255, 0.12);
        box-shadow: 0 18px 50px rgba(9, 18, 31, 0.24);
    }
    .hero h1 { margin: 0; font-size: 2.5rem; line-height: 1.05; }
    .hero p { margin: 0.65rem 0 0; max-width: 58ch; color: rgba(247, 251, 255, 0.86); }
    .chip-row { display: flex; flex-wrap: wrap; gap: 0.6rem; margin-top: 1rem; }
    .chip {
        padding: 0.42rem 0.8rem;
        border-radius: 999px;
        background: rgba(255, 255, 255, 0.1);
        border: 1px solid rgba(255, 255, 255, 0.16);
        font-size: 0.86rem;
    }
    .panel-grid {
        display: grid;
        gap: 0.9rem;
        grid-template-columns: repeat(3, minmax(0, 1fr));
    }
    .metric-grid {
        display: grid;
        gap: 0.9rem;
        grid-template-columns: repeat(5, minmax(0, 1fr));
    }
    .section-card {
        padding: 1rem 1.1rem;
        border-radius: 20px;
        color: #eef5fb;
        border: 1px solid rgba(255, 255, 255, 0.08);
        box-shadow: 0 10px 28px rgba(16, 22, 36, 0.12);
        min-height: 100%;
    }
    .panel-hot { background: linear-gradient(135deg, #7a1820, #d9413a); }
    .panel-temp { background: linear-gradient(135deg, #16324f, #2f638d); }
    .panel-cold { background: linear-gradient(135deg, #153d5c, #477aa7); }
    .panel-wind { background: linear-gradient(135deg, #3a2a63, #6951a3); }
    .panel-map { background: linear-gradient(135deg, #0f4b3f, #2a8a72); }
    .panel-chart { background: linear-gradient(135deg, #7a4317, #c76f2e); }
    .panel-metric-cities { background: linear-gradient(135deg, #14283d, #2a5d89); }
    .panel-metric-temp { background: linear-gradient(135deg, #7a1820, #d9413a); }
    .panel-metric-wind { background: linear-gradient(135deg, #3a2a63, #6951a3); }
    .panel-metric-humidity { background: linear-gradient(135deg, #0f4b3f, #2a8a72); }
    .panel-metric-samples { background: linear-gradient(135deg, #7a4317, #c76f2e); }
    .section-card strong {
        display: block;
        margin-bottom: 0.35rem;
        font-size: 0.98rem;
        letter-spacing: 0.01em;
    }
    .section-card span {
        color: rgba(238, 245, 251, 0.8);
    }
    </style>
    """,
    unsafe_allow_html=True,
)

df = get_cleaned_weather_data()

st.markdown(
    """
    <div class="hero">
        <h1>🌤️ Krajowy system monitorowania pogody - ostatnie 14 dni</h1>
        <p>
            W jednym miejscu znajduje się najważniejsze podsumowanie danych z Open-Meteo, a poniżej można przejść do wykresów i mapy, aby dokładniej przeanalizować pogodę z ostatnich 14 dni.
        </p>
        <div class="chip-row">
            <span class="chip">Open-Meteo</span>
            <span class="chip">Ostatnie 14 dni</span>
            <span class="chip">Analiza pogody</span>
            <span class="chip">5 miast</span>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

st.markdown("<div style='height: 1.1rem;'></div>", unsafe_allow_html=True)

if df.empty:
    st.error("Nie udało się załadować danych pogodowych. Sprawdź połączenie z API lub plikami bazy danych.")
else:
    st.subheader("Stan zbioru")
    st.markdown("<div class='metric-grid'>", unsafe_allow_html=True)
    col1, col2, col3, col4, col5 = st.columns(5)

    with col1:
        st.markdown(f"<div class='section-card panel-metric-cities'><strong>Miasta</strong><br>{df['miasto'].nunique()}</div>", unsafe_allow_html=True)
    with col2:
        st.markdown(f"<div class='section-card panel-metric-temp'><strong>Średnia temperatura</strong><br>{df['temperatura'].mean():.1f} °C</div>", unsafe_allow_html=True)
    with col3:
        st.markdown(f"<div class='section-card panel-metric-wind'><strong>Średnia prędkość wiatru</strong><br>{df['predkosc_wiatru'].mean():.1f} km/h</div>", unsafe_allow_html=True)
    with col4:
        st.markdown(f"<div class='section-card panel-metric-humidity'><strong>Średnia wilgotność</strong><br>{df['wilgotnosc'].mean():.1f} %</div>", unsafe_allow_html=True)
    with col5:
        st.markdown(f"<div class='section-card panel-metric-samples'><strong>Liczba próbek</strong><br>{len(df):,}".replace(",", " ") + "</div>", unsafe_allow_html=True)

    st.markdown("</div>", unsafe_allow_html=True)

    st.markdown("<div style='height: 0.8rem;'></div>", unsafe_allow_html=True)

    row_max_temp = df.loc[df["temperatura"].idxmax()]
    row_min_temp = df.loc[df["temperatura"].idxmin()]
    row_max_wind = df.loc[df["predkosc_wiatru"].idxmax()]

    st.markdown("<div class='panel-grid'>", unsafe_allow_html=True)
    left, middle, right = st.columns(3)

    with left:
        st.markdown(
            f"<div class='section-card panel-hot'><strong>Najwyższa temperatura</strong><br>{row_max_temp['temperatura']:.1f} °C<br><span>{row_max_temp['miasto']} · {row_max_temp['data']}</span></div>",
            unsafe_allow_html=True,
        )
    with middle:
        st.markdown(
            f"<div class='section-card panel-cold'><strong>Najniższa temperatura</strong><br>{row_min_temp['temperatura']:.1f} °C<br><span>{row_min_temp['miasto']} · {row_min_temp['data']}</span></div>",
            unsafe_allow_html=True,
        )
    with right:
        st.markdown(
            f"<div class='section-card panel-wind'><strong>Najsilniejszy wiatr</strong><br>{row_max_wind['predkosc_wiatru']:.1f} km/h<br><span>{row_max_wind['miasto']} · {row_max_wind['data']}</span></div>",
            unsafe_allow_html=True,
        )
    st.markdown("</div>", unsafe_allow_html=True)

    st.markdown("<div style='height: 0.9rem;'></div>", unsafe_allow_html=True)
    st.subheader("Podgląd danych")
    lista_miast_podglad = ["Wszystkie"] + sorted(df["miasto"].unique().tolist())
    wybrane_miasto_podglad = st.selectbox("Filtr podglądu", options=lista_miast_podglad, key="preview_city")

    df_preview = df if wybrane_miasto_podglad == "Wszystkie" else df[df["miasto"] == wybrane_miasto_podglad]
    st.dataframe(
        df_preview[["miasto", "data_czas", "temperatura", "wilgotnosc", "predkosc_wiatru", "pora_dnia", "komfort_termiczny"]].tail(12),
        use_container_width=True,
        hide_index=True,
    )