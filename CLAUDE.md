# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this project is

A Jupyter notebook for fetching daily agricultural weather data from the [Open-Meteo archive API](https://open-meteo.com/) for olive grove locations in northern Greece, saving results to CSV.

## Running the dashboard app

```bash
pip install -r requirements.txt
streamlit run app.py
```

Opens at `http://localhost:8501`. Data is cached for 24 hours (`st.cache_data(ttl=86400)`); use the sidebar "Refresh data" button to force a re-fetch.

## Running the notebook

```bash
jupyter notebook weather-check.ipynb
# or
jupyter lab weather-check.ipynb
```

Run cells sequentially. The main data-fetch-and-export logic is the large cell containing the `fetch_weather` / `write_csv` / `print_summary` functions and the `if __name__ == "__main__"` block at the bottom.

## App architecture

`fetch.py` is the single data-access module — it owns the API call, variable list, column renaming, and the seconds→hours conversion for sunshine/daylight. `app.py` imports from it and never touches the API directly. The 24h cache in `app.py` means the app re-fetches once per day on Streamlit Cloud without any scheduled job.

To deploy to Streamlit Community Cloud: push to GitHub, then connect the repo at `share.streamlit.io` — no secrets or config needed.

## Key design details

**API**: Open-Meteo archive API (`https://archive-api.open-meteo.com/v1/archive`) — free, no API key required. The archive has a 5–7 day lag, so `END_DATE` is auto-capped to `today - 7 days`.

**Coordinates in use**:
- `(41.13, 24.89)` — earlier exploration cells
- `(40.56, 24.52)` — the active grove location used for the main export

**Output files**:
| File | Column language |
|------|----------------|
| `olive_weather.csv` | Greek |
| `olive_weather_greek.csv` | Greek (same schema) |
| `olive_weather_english.csv` | English |

**Unit gotcha**: `sunshine_duration` and `daylight_duration` are returned in **seconds** by the API. The `postprocess()` function divides them by 3600 before writing to CSV so the column values are in hours.

**21 daily variables fetched**: precipitation, rain, snowfall, ET₀, max/min/mean temperature, feels-like max/min, rain hours, max wind speed & gusts, solar radiation, sunshine duration, daylight duration, max/min humidity, soil moisture (0–7 cm, 7–28 cm), soil temperature, and VPD.

## CSV column mapping

`COLUMN_NAMES` (English) and `COLUMN_NAMES_GR` (Greek) dicts in the notebook map Open-Meteo variable names to friendly CSV headers. If adding new variables, update both dicts and `DAILY_VARIABLES` list.
