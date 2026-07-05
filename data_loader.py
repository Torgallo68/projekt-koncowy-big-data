import streamlit as st
import pandas as pd
import requests
import numpy as np

__all__ = ["get_cleaned_weather_data"]

CITIES = {
    "Warszawa": {"lat": 52.23, "lon": 21.01},
    "Kraków": {"lat": 50.06, "lon": 19.94},
    "Wrocław": {"lat": 51.11, "lon": 17.04},
    "Gdańsk": {"lat": 54.35, "lon": 18.65},
    "Poznań": {"lat": 52.41, "lon": 16.93},
}

@st.cache_data(ttl=3600)
def get_cleaned_weather_data():
    frames = []
    
    for city_name, coords in CITIES.items():
        url = (
            f"https://api.open-meteo.com/v1/forecast"
            f"?latitude={coords['lat']}&longitude={coords['lon']}"
            f"&hourly=temperature_2m,relative_humidity_2m,precipitation,wind_speed_10m"
            f"&past_days=14&forecast_days=0"
        )
        
        try:
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            data = response.json()
            
            df_city = pd.DataFrame({
                "timestamp": data["hourly"]["time"],
                "temperatura": data["hourly"]["temperature_2m"],
                "wilgotnosc": data["hourly"]["relative_humidity_2m"],
                "opady": data["hourly"]["precipitation"],
                "predkosc_wiatru": data["hourly"]["wind_speed_10m"]
            })
            
            df_city["data_czas"] = pd.to_datetime(df_city["timestamp"])
            df_city = df_city.drop(columns=["timestamp"])
            
            for col in ["temperatura", "wilgotnosc", "predkosc_wiatru"]:
                mean = df_city[col].mean()
                std = df_city[col].std()
                df_city.loc[np.abs(df_city[col] - mean) > (3 * std), col] = np.nan
            
            df_city = df_city.interpolate(method='linear')
            
            df_city["miasto"] = city_name
            df_city["szerokosc_geogr"] = coords["lat"]
            df_city["dlugosc_geogr"] = coords["lon"]
            
            df_city["data"] = df_city["data_czas"].dt.date
            df_city["godzina"] = df_city["data_czas"].dt.hour
            df_city["dzien_tygodnia"] = df_city["data_czas"].dt.strftime('%A')
            
            df_city["pora_dnia"] = pd.cut(
                df_city["godzina"],
                bins=[-1, 5, 11, 17, 23],
                labels=["Noc", "Poranek", "Popołudnie", "Wieczór"]
            )
            
            df_city["komfort_termiczny"] = pd.cut(
                df_city["temperatura"],
                bins=[-99, 5, 15, 25, 99],
                labels=["Zimno", "Chłodno", "Ciepło", "Gorąco"]
            )
            
            frames.append(df_city)
            
        except requests.exceptions.RequestException as e:
            st.error(f"Błąd pobierania danych: {e}")
            return pd.DataFrame()
            
    if frames:
        return pd.concat(frames, ignore_index=True)
    return pd.DataFrame()