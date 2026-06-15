import requests
import pandas as pd
from datetime import date, timedelta

LATITUDE = 41.13
LONGITUDE = 24.89
START_DATE = "2025-01-01"

DAILY_VARIABLES = [
    "precipitation_sum",
    "rain_sum",
    "snowfall_sum",
    "et0_fao_evapotranspiration",
    "temperature_2m_max",
    "temperature_2m_min",
    "temperature_2m_mean",
    "apparent_temperature_max",
    "apparent_temperature_min",
    "precipitation_hours",
    "wind_speed_10m_max",
    "wind_gusts_10m_max",
    "shortwave_radiation_sum",
    "sunshine_duration",
    "daylight_duration",
    "relative_humidity_2m_max",
    "relative_humidity_2m_min",
    "soil_moisture_0_to_7cm_mean",
    "soil_moisture_7_to_28cm_mean",
    "soil_temperature_0_to_7cm_mean",
    "vapour_pressure_deficit_max",
]

COLUMN_NAMES = {
    "precipitation_sum":              "precipitation_mm",
    "rain_sum":                       "rain_mm",
    "snowfall_sum":                   "snowfall_cm",
    "et0_fao_evapotranspiration":     "et0_mm",
    "temperature_2m_max":             "temp_max_c",
    "temperature_2m_min":             "temp_min_c",
    "temperature_2m_mean":            "temp_mean_c",
    "apparent_temperature_max":       "feels_max_c",
    "apparent_temperature_min":       "feels_min_c",
    "precipitation_hours":            "rain_hours",
    "wind_speed_10m_max":             "wind_max_kmh",
    "wind_gusts_10m_max":             "wind_gusts_kmh",
    "shortwave_radiation_sum":        "solar_mj_m2",
    "sunshine_duration":              "sunshine_hours",
    "daylight_duration":              "daylight_hours",
    "relative_humidity_2m_max":       "humidity_max_pct",
    "relative_humidity_2m_min":       "humidity_min_pct",
    "soil_moisture_0_to_7cm_mean":    "soil_moisture_0_7cm",
    "soil_moisture_7_to_28cm_mean":   "soil_moisture_7_28cm",
    "soil_temperature_0_to_7cm_mean": "soil_temp_c",
    "vapour_pressure_deficit_max":    "vpd_max_kpa",
}


def fetch_weather(
    lat: float = LATITUDE,
    lon: float = LONGITUDE,
    start_date: str = START_DATE,
    end_date: str | None = None,
) -> pd.DataFrame:
    if end_date is None:
        end_date = (date.today() - timedelta(days=7)).strftime("%Y-%m-%d")

    response = requests.get(
        "https://archive-api.open-meteo.com/v1/archive",
        params={
            "latitude":   lat,
            "longitude":  lon,
            "start_date": start_date,
            "end_date":   end_date,
            "daily":      ",".join(DAILY_VARIABLES),
            "timezone":   "auto",
        },
        timeout=30,
    )
    response.raise_for_status()
    daily = response.json()["daily"]

    n = len(daily["time"])
    rows = []
    for i, day in enumerate(daily["time"]):
        row: dict = {"date": pd.Timestamp(day)}
        for var in DAILY_VARIABLES:
            val = daily.get(var, [None] * n)[i]
            if var in ("sunshine_duration", "daylight_duration") and val is not None:
                val = round(val / 3600, 2)
            row[COLUMN_NAMES[var]] = val
        rows.append(row)

    return pd.DataFrame(rows)
