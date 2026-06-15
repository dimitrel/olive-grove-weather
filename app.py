import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from fetch import fetch_weather, LATITUDE, LONGITUDE

st.set_page_config(
    page_title="Olive Grove Weather · Xanthi",
    page_icon="🫒",
    layout="wide",
)

# ── Data ───────────────────────────────────────────────────────────────────────

@st.cache_data(ttl=86_400, show_spinner="Fetching weather data…")
def load_data() -> pd.DataFrame:
    return fetch_weather()


df = load_data()

# ── Sidebar ────────────────────────────────────────────────────────────────────

with st.sidebar:
    st.title("🫒 Olive Grove")
    st.caption(f"Lat {LATITUDE} · Lon {LONGITUDE}\nNear Xanthi, Greece")
    st.divider()

    lang = st.radio("Language / Γλώσσα", ["English", "Ελληνικά"], horizontal=True)
    GR = lang == "Ελληνικά"

    st.divider()

    min_date = df["date"].min().date()
    max_date = df["date"].max().date()

    date_range = st.date_input(
        "Date range" if not GR else "Χρονικό διάστημα",
        value=(min_date, max_date),
        min_value=min_date,
        max_value=max_date,
    )

    if st.button("🔄 Refresh data" if not GR else "🔄 Ανανέωση δεδομένων", use_container_width=True):
        st.cache_data.clear()
        st.rerun()

    st.caption(f"Archive API · data through {max_date} (~7-day lag)")

# ── Filter ─────────────────────────────────────────────────────────────────────

if isinstance(date_range, (list, tuple)) and len(date_range) == 2:
    start, end = date_range
    mask = (df["date"].dt.date >= start) & (df["date"].dt.date <= end)
    view = df[mask].copy()
else:
    view = df.copy()

# ── Header ─────────────────────────────────────────────────────────────────────

st.title("Olive Grove Weather Dashboard")
st.caption("Xanthi region, Greece · Source: Open-Meteo Archive API (ERA5 reanalysis)")

# ── Current conditions ─────────────────────────────────────────────────────────

latest = df.iloc[-1]
prev   = df.iloc[-2]

st.subheader(f"{'Latest available' if not GR else 'Τελευταία διαθέσιμη ημέρα'} — {latest['date'].strftime('%A, %d %b %Y')}")

c1, c2, c3, c4, c5 = st.columns(5)
c1.metric(
    "Max temp" if not GR else "Μέγιστη θερμ.",
    f"{latest['temp_max_c']:.1f} °C",
    f"{latest['temp_max_c'] - prev['temp_max_c']:+.1f}",
    help=(
        "Highest air temperature at 2 m above ground for the day. ERA5 reanalysis; typical accuracy ±1–2 °C vs. station observations."
        if not GR else
        "Υψηλότερη θερμοκρασία αέρα στα 2 μ. για την ημέρα. Επανανάλυση ERA5· τυπική ακρίβεια ±1–2 °C σε σχέση με σταθμούς παρατήρησης."
    ),
)
c1.caption("Μέγιστη Θερμοκρασία")

c2.metric(
    "Min temp" if not GR else "Ελάχιστη θερμ.",
    f"{latest['temp_min_c']:.1f} °C",
    f"{latest['temp_min_c'] - prev['temp_min_c']:+.1f}",
    help=(
        "Lowest air temperature at 2 m above ground for the day. Reliable for frost-risk assessment; local cold-air pooling in valleys may not be captured at ERA5's 28 km grid."
        if not GR else
        "Χαμηλότερη θερμοκρασία αέρα στα 2 μ. για την ημέρα. Αξιόπιστη για εκτίμηση κινδύνου παγετού· η τοπική συγκέντρωση ψυχρού αέρα σε κοιλάδες ενδέχεται να μην αποτυπώνεται στο πλέγμα 28 χλμ του ERA5."
    ),
)
c2.caption("Ελάχιστη Θερμοκρασία")

c3.metric(
    "Rainfall" if not GR else "Κατακρημνίσματα",
    f"{latest['precipitation_mm']:.1f} mm",
    help=(
        "Total precipitation (rain + snow water equivalent) for the day. ERA5 tends to smooth out convective events; daily values can differ from a rain gauge by 20–40%, but monthly totals are within ~10%."
        if not GR else
        "Συνολικά κατακρημνίσματα (βροχή + ισοδύναμο νερού χιονιού) για την ημέρα. Το ERA5 τείνει να εξομαλύνει συναγωγικά γεγονότα· οι ημερήσιες τιμές μπορεί να διαφέρουν από βροχόμετρο κατά 20–40%, αλλά οι μηνιαίες τιμές είναι εντός ~10%."
    ),
)
c3.caption("Κατακρημνίσματα")

c4.metric(
    "Humidity (max)" if not GR else "Υγρασία (μέγ.)",
    f"{latest['humidity_max_pct']:.0f} %",
    help=(
        "Maximum relative humidity at 2 m during the day. Key indicator for fungal disease risk (e.g. olive leaf spot). ERA5 humidity is generally well-represented; accuracy ±5–10 %."
        if not GR else
        "Μέγιστη σχετική υγρασία στα 2 μ. κατά τη διάρκεια της ημέρας. Βασικός δείκτης κινδύνου μυκητολογικών ασθενειών (π.χ. κυκλοκόνιο ελιάς). Η υγρασία ERA5 αντιπροσωπεύεται γενικά καλά· ακρίβεια ±5–10%."
    ),
)
c4.caption("Μέγιστη Υγρασία")

c5.metric(
    "Wind (max)" if not GR else "Άνεμος (μέγ.)",
    f"{latest['wind_max_kmh']:.0f} km/h",
    help=(
        "Maximum 10-minute sustained wind speed at 10 m above ground. ERA5 can underestimate peak gusts in complex terrain like the hills around Xanthi; treat as a lower-bound estimate."
        if not GR else
        "Μέγιστη διατηρούμενη ταχύτητα ανέμου 10 λεπτών στα 10 μ. Το ERA5 μπορεί να υποεκτιμά τις μέγιστες ριπές σε σύνθετο έδαφος όπως οι λόφοι γύρω από την Ξάνθη· να θεωρείτε ως κατώτατη εκτίμηση."
    ),
)
c5.caption("Μέγιστος Άνεμος")

st.divider()

# ── Tabs ───────────────────────────────────────────────────────────────────────

tab_temp, tab_rain, tab_olive, tab_about = st.tabs([
    "🌡 Temperature" if not GR else "🌡 Θερμοκρασία",
    "🌧 Rainfall & Water" if not GR else "🌧 Βροχή & Νερό",
    "🫒 Olive Metrics" if not GR else "🫒 Δείκτες Ελαιώνα",
    "ℹ️ About the data" if not GR else "ℹ️ Σχετικά με τα δεδομένα",
])

# ── Temperature ────────────────────────────────────────────────────────────────

with tab_temp:
    fig = go.Figure()
    fig.add_scatter(
        x=view["date"], y=view["temp_max_c"],
        name="Max" if not GR else "Μέγιστη", line=dict(color="#e74c3c"), mode="lines",
    )
    fig.add_scatter(
        x=view["date"], y=view["temp_mean_c"],
        name="Mean" if not GR else "Μέση", line=dict(color="#f39c12"), mode="lines",
    )
    fig.add_scatter(
        x=view["date"], y=view["temp_min_c"],
        name="Min" if not GR else "Ελάχιστη", line=dict(color="#3498db"), mode="lines",
        fill="tonexty", fillcolor="rgba(52,152,219,0.06)",
    )
    fig.add_hline(y=0, line_dash="dot", line_color="gray", annotation_text="0 °C")
    fig.update_layout(
        yaxis_title="°C",
        hovermode="x unified",
        legend=dict(orientation="h", yanchor="bottom", y=1.02),
        margin=dict(t=10),
    )
    st.plotly_chart(fig, use_container_width=True)

    expander_label = "About temperature data" if not GR else "Σχετικά με τα δεδομένα θερμοκρασίας"
    with st.expander(expander_label):
        if not GR:
            st.markdown("""
**Source:** ERA5 reanalysis (ECMWF) via Open-Meteo Archive API. ERA5 uses a global atmospheric model
assimilating millions of observations (radiosondes, satellites, surface stations) to produce a consistent
gridded dataset at ~28 km horizontal resolution.

**How it's calculated:** The ERA5 model outputs hourly 2 m air temperature. Open-Meteo aggregates these
to daily max, min, and mean.

**Accuracy:** Typically ±1–2 °C against station observations for daily max/min. Mean temperature is usually
within 1 °C. The Xanthi region has moderate terrain complexity; valley stations may record lower minimums
than the ERA5 grid cell suggests due to cold-air drainage — a phenomenon ERA5 smooths over at 28 km scale.
            """)
        else:
            st.markdown("""
**Πηγή:** Επανανάλυση ERA5 (ECMWF) μέσω Open-Meteo Archive API. Το ERA5 χρησιμοποιεί ένα παγκόσμιο
ατμοσφαιρικό μοντέλο που αφομοιώνει εκατομμύρια παρατηρήσεις (ραδιοβολίδες, δορυφόρους, σταθμούς
επιφάνειας) για να παράγει ένα συνεκτικό πλεγματικό σύνολο δεδομένων με οριζόντια ανάλυση ~28 χλμ.

**Πώς υπολογίζεται:** Το μοντέλο ERA5 εξάγει ωριαία θερμοκρασία αέρα στα 2 μ. Το Open-Meteo
συγκεντρώνει αυτά σε ημερήσια μέγιστη, ελάχιστη και μέση τιμή.

**Ακρίβεια:** Τυπικά ±1–2 °C σε σχέση με σταθμούς παρατήρησης για ημερήσια μέγιστη/ελάχιστη. Η μέση
θερμοκρασία είναι συνήθως εντός 1 °C. Η περιοχή της Ξάνθης έχει μέτρια πολυπλοκότητα εδάφους· οι
σταθμοί κοιλάδας μπορεί να καταγράφουν χαμηλότερες ελάχιστες τιμές από ό,τι υποδηλώνει το κελί
πλέγματος ERA5, λόγω αποστράγγισης ψυχρού αέρα — ένα φαινόμενο που το ERA5 εξομαλύνει σε κλίμακα 28 χλμ.
            """)

# ── Rainfall & Water ───────────────────────────────────────────────────────────

with tab_rain:
    col_a, col_b = st.columns(2)

    with col_a:
        st.subheader("Daily precipitation" if not GR else "Ημερήσια κατακρημνίσματα")
        fig_rain = px.bar(
            view, x="date", y="precipitation_mm",
            color_discrete_sequence=["#3498db"],
        )
        fig_rain.update_layout(yaxis_title="mm", showlegend=False, margin=dict(t=10))
        st.plotly_chart(fig_rain, use_container_width=True)

    with col_b:
        st.subheader("Water balance (P − ET₀)" if not GR else "Υδατικό ισοζύγιο (P − ET₀)")
        view["daily_balance"]      = view["precipitation_mm"] - view["et0_mm"]
        view["cumulative_balance"] = view["daily_balance"].cumsum()

        fig_wb = go.Figure()
        fig_wb.add_bar(
            x=view["date"], y=view["daily_balance"],
            name="Daily P−ET₀" if not GR else "Ημερήσιο P−ET₀",
            marker_color=["#3498db" if v >= 0 else "#e74c3c" for v in view["daily_balance"]],
        )
        fig_wb.add_scatter(
            x=view["date"], y=view["cumulative_balance"],
            name="Cumulative" if not GR else "Αθροιστικό", yaxis="y2",
            line=dict(color="#2c3e50", width=2),
        )
        fig_wb.update_layout(
            yaxis=dict(title="mm/day" if not GR else "mm/ημέρα"),
            yaxis2=dict(title="Cumulative mm" if not GR else "Αθροιστικό mm", overlaying="y", side="right"),
            hovermode="x unified",
            legend=dict(orientation="h", yanchor="bottom", y=1.02),
            margin=dict(t=10),
        )
        st.plotly_chart(fig_wb, use_container_width=True)

    st.subheader("Soil moisture" if not GR else "Υγρασία εδάφους")
    fig_soil = go.Figure()
    fig_soil.add_scatter(
        x=view["date"], y=view["soil_moisture_0_7cm"],
        name="0–7 cm", line=dict(color="#8e44ad"),
    )
    fig_soil.add_scatter(
        x=view["date"], y=view["soil_moisture_7_28cm"],
        name="7–28 cm", line=dict(color="#27ae60"),
    )
    fig_soil.update_layout(
        yaxis_title="m³/m³",
        hovermode="x unified",
        legend=dict(orientation="h", yanchor="bottom", y=1.02),
        margin=dict(t=10),
    )
    st.plotly_chart(fig_soil, use_container_width=True)

    expander_label = "About rainfall, water balance & soil moisture" if not GR else "Σχετικά με βροχή, υδατικό ισοζύγιο & υγρασία εδάφους"
    with st.expander(expander_label):
        if not GR:
            st.markdown("""
**Precipitation — source & calculation:**
ERA5 total precipitation is a model output combining large-scale and convective rainfall plus snowfall
(expressed as water equivalent). Open-Meteo also provides `rain_sum` (liquid only) and `snowfall_sum`
(in cm of snow depth). The bar chart shows `precipitation_sum`, which is the total.

**Precipitation — accuracy:**
ERA5 has lower accuracy for precipitation than for temperature. Daily values can deviate 20–40% from
a rain gauge because ERA5 distributes rainfall over a 28 km cell and tends to under-capture intense,
localised convective storms. Monthly totals are more reliable (typically within 10–15%). Use this data
for seasonal and trend analysis rather than precise event measurement.

**Water balance (P − ET₀):**
Computed daily as `precipitation_sum − et0_fao_evapotranspiration`. A positive value means more water
arrived than the atmosphere demanded; negative means the crop had to draw on soil reserves. The cumulative
line shows whether the season is building or depleting water reserves over the selected period.

**Soil moisture — source & calculation:**
ERA5 land surface model (HTESSEL) simulates soil moisture in four layers. Open-Meteo exposes the top two:
0–7 cm (surface layer) and 7–28 cm (root zone for shallow-rooted crops). Values are in m³ water per m³
soil (volumetric water content). Soil field capacity for loam is roughly 0.30–0.35 m³/m³; wilting point
~0.10–0.15 m³/m³.

**Soil moisture — accuracy:**
ERA5 soil moisture represents a model land surface, not measured field conditions. The absolute values
are not calibrated to your specific soil type; treat trends and relative changes as meaningful rather
than comparing exact numbers to a soil probe. Accuracy improves at weekly+ timescales.
            """)
        else:
            st.markdown("""
**Κατακρημνίσματα — πηγή & υπολογισμός:**
Τα συνολικά κατακρημνίσματα ERA5 είναι έξοδος μοντέλου που συνδυάζει μεγάλης κλίμακας και συναγωγική
βροχόπτωση καθώς και χιονόπτωση (εκφρασμένη ως ισοδύναμο νερού). Το Open-Meteo παρέχει επίσης
`rain_sum` (μόνο υγρό) και `snowfall_sum` (σε cm βάθους χιονιού). Το γράφημα ράβδων δείχνει το
`precipitation_sum`, που είναι το σύνολο.

**Κατακρημνίσματα — ακρίβεια:**
Το ERA5 έχει χαμηλότερη ακρίβεια για τα κατακρημνίσματα από ό,τι για τη θερμοκρασία. Οι ημερήσιες τιμές
μπορεί να αποκλίνουν 20–40% από ένα βροχόμετρο, επειδή το ERA5 κατανέμει τη βροχόπτωση σε ένα κελί
28 χλμ και τείνει να υποεκτιμά έντονες, τοπικές καταιγίδες. Οι μηνιαίες τιμές είναι πιο αξιόπιστες
(τυπικά εντός 10–15%). Χρησιμοποιήστε αυτά τα δεδομένα για εποχιακή ανάλυση τάσεων, όχι για ακριβή
μέτρηση.

**Υδατικό ισοζύγιο (P − ET₀):**
Υπολογίζεται καθημερινά ως `precipitation_sum − et0_fao_evapotranspiration`. Θετική τιμή σημαίνει ότι
έφτασε περισσότερο νερό από όσο απαίτησε η ατμόσφαιρα· αρνητική σημαίνει ότι η καλλιέργεια έπρεπε να
αντλήσει από τα αποθέματα εδάφους. Η αθροιστική γραμμή δείχνει αν η εποχή οικοδομεί ή εξαντλεί
αποθέματα νερού στην επιλεγμένη περίοδο.

**Υγρασία εδάφους — πηγή & υπολογισμός:**
Το μοντέλο επιφάνειας γης ERA5 (HTESSEL) προσομοιώνει την υγρασία εδάφους σε τέσσερα στρώματα.
Το Open-Meteo εκθέτει τα δύο επάνω: 0–7 cm (επιφανειακό) και 7–28 cm (ζώνη ριζών). Οι τιμές είναι
σε m³ νερού ανά m³ εδάφους. Η υδατοϊκανότητα αμμοαργιλώδους εδάφους είναι ~0,30–0,35 m³/m³·
σημείο μαρασμού ~0,10–0,15 m³/m³.

**Υγρασία εδάφους — ακρίβεια:**
Η υγρασία εδάφους ERA5 αντιπροσωπεύει μοντελοποιημένη επιφάνεια γης, όχι μετρημένες συνθήκες αγρού.
Οι απόλυτες τιμές δεν βαθμονομούνται για τον τύπο εδάφους σας· οι τάσεις και οι σχετικές μεταβολές
είναι αξιόπιστες. Η ακρίβεια βελτιώνεται σε εβδομαδιαίες+ χρονικές κλίμακες.
            """)

# ── Olive Metrics ──────────────────────────────────────────────────────────────

with tab_olive:
    st.subheader("Season summary" if not GR else "Περίληψη εποχής")

    total_rain    = view["precipitation_mm"].sum()
    total_et0     = view["et0_mm"].sum()
    water_balance = total_rain - total_et0
    frost_days    = int((view["temp_min_c"] < 0).sum())
    rainy_days    = int((view["precipitation_mm"] > 0.5).sum())

    m1, m2, m3, m4, m5 = st.columns(5)
    m1.metric(
        "Total rainfall" if not GR else "Συνολική βροχή",
        f"{total_rain:.0f} mm",
        help=(
            "Sum of daily precipitation over the selected period."
            if not GR else
            "Άθροισμα ημερήσιων κατακρημνισμάτων για την επιλεγμένη περίοδο."
        ),
    )
    m1.caption("Συνολικά Κατακρημνίσματα")

    m2.metric(
        "Total ET₀",
        f"{total_et0:.0f} mm",
        help=(
            "Sum of FAO-56 Penman-Monteith reference evapotranspiration. Scale by crop coefficient Kc ≈ 0.65–0.70 for olives to get actual water need."
            if not GR else
            "Άθροισμα εξατμισοδιαπνοής αναφοράς FAO-56 Penman-Monteith. Πολλαπλασιάστε με τον συντελεστή καλλιέργειας Kc ≈ 0,65–0,70 για ελιές για την πραγματική ανάγκη σε νερό."
        ),
    )
    m2.caption("Συνολική Εξατμισοδιαπνοή")

    m3.metric(
        "Water balance" if not GR else "Υδατικό ισοζύγιο",
        f"{water_balance:+.0f} mm",
        help=(
            "Total rainfall minus total ET₀. Positive = net surplus; negative = deficit met by soil storage or irrigation."
            if not GR else
            "Συνολική βροχή μείον συνολικό ET₀. Θετικό = πλεόνασμα· αρνητικό = έλλειμμα που καλύπτεται από αποθέματα εδάφους ή άρδευση."
        ),
    )
    m3.caption("Υδατικό Ισοζύγιο")

    m4.metric(
        "Frost days (Tmin<0)" if not GR else "Παγετώδεις (Tmin<0)",
        str(frost_days),
        help=(
            "Days where daily minimum temperature dropped below 0 °C. Olive flowers and young shoots are damaged near 0 °C."
            if not GR else
            "Ημέρες με ελάχιστη θερμοκρασία κάτω από 0 °C. Τα άνθη ελιάς και οι νέοι βλαστοί υφίστανται ζημιά κοντά στο 0 °C."
        ),
    )
    m4.caption("Παγετώδεις Ημέρες")

    m5.metric(
        "Rainy days (>0.5mm)" if not GR else "Βροχερές (>0,5mm)",
        str(rainy_days),
        help=(
            "Days with more than 0.5 mm precipitation. The threshold excludes trace amounts that don't meaningfully wet the soil."
            if not GR else
            "Ημέρες με περισσότερα από 0,5 mm κατακρημνίσματα. Το κατώφλι αποκλείει ίχνη που δεν υγραίνουν ουσιαστικά το έδαφος."
        ),
    )
    m5.caption("Βροχερές Ημέρες")

    st.divider()

    col_c, col_d = st.columns(2)

    with col_c:
        st.subheader("Monthly rainfall vs ET₀" if not GR else "Μηνιαία βροχή vs ET₀")
        monthly = (
            view
            .groupby(view["date"].dt.to_period("M"))
            .agg(rain=("precipitation_mm", "sum"), et0=("et0_mm", "sum"))
            .reset_index()
        )
        monthly["date"] = monthly["date"].dt.to_timestamp()

        fig_mo = go.Figure()
        fig_mo.add_bar(
            x=monthly["date"], y=monthly["rain"],
            name="Rainfall" if not GR else "Βροχή", marker_color="#3498db",
        )
        fig_mo.add_scatter(
            x=monthly["date"], y=monthly["et0"],
            name="ET₀", line=dict(color="#e74c3c", width=2),
        )
        fig_mo.update_layout(
            yaxis_title="mm",
            hovermode="x unified",
            legend=dict(orientation="h", yanchor="bottom", y=1.02),
            margin=dict(t=10),
        )
        st.plotly_chart(fig_mo, use_container_width=True)

    with col_d:
        st.subheader("Vapour pressure deficit (drought stress)" if not GR else "Έλλειμμα ατμών (υδατικό στρες)")
        fig_vpd = px.line(
            view, x="date", y="vpd_max_kpa",
            color_discrete_sequence=["#e67e22"],
        )
        fig_vpd.add_hline(
            y=1.5, line_dash="dash", line_color="red",
            annotation_text="Stress threshold 1.5 kPa" if not GR else "Κατώφλι στρες 1,5 kPa",
        )
        fig_vpd.update_layout(
            yaxis_title="kPa",
            showlegend=False,
            margin=dict(t=10),
        )
        st.plotly_chart(fig_vpd, use_container_width=True)

    expander_label = "About ET₀, VPD, and olive-specific thresholds" if not GR else "Σχετικά με ET₀, ΕΑΒ και κατώφλια ελιάς"
    with st.expander(expander_label):
        if not GR:
            st.markdown("""
**ET₀ — Penman-Monteith reference evapotranspiration:**
Calculated by Open-Meteo using the FAO-56 Penman-Monteith equation, which combines net radiation,
air temperature, wind speed, and humidity to estimate the water a well-irrigated reference grass crop
would lose. To estimate actual olive water consumption, multiply ET₀ by a crop coefficient:

| Growth stage | Kc (olive) |
|---|---|
| Dormancy (Dec–Feb) | 0.50 |
| Flowering (Apr–May) | 0.65 |
| Fruit set to harvest | 0.70 |
| Post-harvest | 0.55 |

**VPD — Vapour pressure deficit:**
The difference between how much moisture the air *could* hold and how much it actually holds.
Computed as: `VPD = saturation_vapour_pressure(Tmax) × (1 − RHmin/100)`.

| VPD range | Interpretation |
|---|---|
| < 0.5 kPa | Low demand — fungal disease risk |
| 0.5–1.5 kPa | Optimal range for most crops |
| > 1.5 kPa | Elevated stress — stomata close, photosynthesis drops |
| > 2.5 kPa | Severe stress — irrigation critical |

**Frost days:**
The ERA5 2 m minimum temperature is used. Because ERA5 averages over a 28 km cell, it may not capture
frost pockets in low-lying areas. If your grove is in a valley, actual frost risk may be slightly higher
than shown here.
            """)
        else:
            st.markdown("""
**ET₀ — Εξατμισοδιαπνοή αναφοράς Penman-Monteith:**
Υπολογίζεται από το Open-Meteo χρησιμοποιώντας την εξίσωση FAO-56 Penman-Monteith, η οποία συνδυάζει
καθαρή ακτινοβολία, θερμοκρασία αέρα, ταχύτητα ανέμου και υγρασία. Για να εκτιμήσετε την πραγματική
κατανάλωση νερού ελιάς, πολλαπλασιάστε το ET₀ με τον συντελεστή καλλιέργειας:

| Στάδιο ανάπτυξης | Kc (ελιά) |
|---|---|
| Λήθαργος (Δεκ–Φεβ) | 0,50 |
| Άνθηση (Απρ–Μάι) | 0,65 |
| Καρπόδεση έως συγκομιδή | 0,70 |
| Μετά τη συγκομιδή | 0,55 |

**ΕΑΒ — Έλλειμμα ατμών (VPD):**
Η διαφορά μεταξύ της υγρασίας που θα μπορούσε να φέρει ο αέρας και αυτής που πραγματικά φέρει.
Υπολογισμός: `ΕΑΒ = τάση_κορεσμένων_ατμών(Tmax) × (1 − RHmin/100)`.

| Εύρος ΕΑΒ | Ερμηνεία |
|---|---|
| < 0,5 kPa | Χαμηλή ζήτηση — κίνδυνος μυκητολογικής ασθένειας |
| 0,5–1,5 kPa | Βέλτιστο εύρος για τις περισσότερες καλλιέργειες |
| > 1,5 kPa | Αυξημένο στρες — τα στόματα κλείνουν, η φωτοσύνθεση μειώνεται |
| > 2,5 kPa | Σοβαρό στρες — η άρδευση είναι κρίσιμη |

**Παγετώδεις ημέρες:**
Χρησιμοποιείται η ελάχιστη θερμοκρασία ERA5 στα 2 μ. Επειδή το ERA5 υπολογίζει μέσο όρο σε κελί
28 χλμ, ενδέχεται να μην αποτυπώνει παγετώδεις τσέπες σε χαμηλά σημεία. Εάν ο ελαιώνας βρίσκεται
σε κοιλάδα, ο πραγματικός κίνδυνος παγετού μπορεί να είναι ελαφρώς υψηλότερος από αυτόν που εμφανίζεται.
            """)

# ── About the data ─────────────────────────────────────────────────────────────

with tab_about:
    if not GR:
        st.subheader("Data source")
        st.markdown("""
All data comes from the **[Open-Meteo Archive API](https://open-meteo.com/en/docs/historical-weather-api)**,
which serves **ERA5 reanalysis** data produced by the **European Centre for Medium-Range Weather Forecasts (ECMWF)**.

ERA5 is widely regarded as the most accurate global historical weather dataset available without a commercial
license. It is produced by assimilating billions of observations — weather stations, radiosondes, aircraft,
and satellites — into a physical atmospheric model to create a spatially and temporally consistent record
back to 1940.

| Property | Value |
|---|---|
| Spatial resolution | ~28 km (0.25°) |
| Temporal resolution | Hourly (aggregated to daily here) |
| Archive lag | ~5–7 days (model processing time) |
| Coverage | 1940 – present |
| Cost | Free, no API key required |
| Licence | Copernicus Climate Change Service |
        """)

        st.divider()
        st.subheader("Metric reference")
        st.markdown("""
#### Temperature

| Metric | Description | Typical accuracy vs. station |
|---|---|---|
| Max temp (°C) | Highest 2 m air temp of the day | ±1–2 °C |
| Min temp (°C) | Lowest 2 m air temp of the day | ±1–2 °C (may understate valley frost) |
| Mean temp (°C) | Average of hourly 2 m temps | ±1 °C |
| Feels-like max/min (°C) | Apparent temperature accounting for wind and humidity | ±2–3 °C |

#### Precipitation

| Metric | Description | Typical accuracy |
|---|---|---|
| Precipitation (mm) | Total rain + snowfall water equivalent | ±20–40% daily; ±10% monthly |
| Rain (mm) | Liquid precipitation only | Same as above |
| Snowfall (cm) | Snow depth equivalent | Less reliable; ERA5 smooths orographic snow |
| Rain hours | Hours of the day with precipitation > 0 | Qualitative; derived from model |

#### Evapotranspiration & water

| Metric | Description | Typical accuracy |
|---|---|---|
| ET₀ (mm) | FAO-56 Penman-Monteith reference ET for grass | ±10–15% |
| Water balance (mm) | Precipitation − ET₀ | Combined error of both inputs |
| Soil moisture 0–7 cm (m³/m³) | Volumetric water content, top layer | Trends reliable; absolute values soil-type dependent |
| Soil moisture 7–28 cm (m³/m³) | Root-zone layer | Same caveat |

#### Solar & humidity

| Metric | Description | Typical accuracy |
|---|---|---|
| Solar radiation (MJ/m²) | Total shortwave radiation reaching the surface | ±5–10% |
| Sunshine hours | Hours with radiation > 120 W/m² | ±0.5 h/day |
| Humidity max/min (%) | Relative humidity at 2 m | ±5–10 % |
| VPD max (kPa) | Peak vapour pressure deficit; derived from Tmax and RHmin | ±0.1–0.2 kPa |

#### Wind

| Metric | Description | Typical accuracy |
|---|---|---|
| Wind max (km/h) | Max 10 m sustained wind speed | ±15–25%; ERA5 underestimates in complex terrain |
| Wind gusts (km/h) | Max instantaneous gust at 10 m | Lower accuracy; treat as indicative |
        """)

        st.divider()
        st.subheader("Greek / English metric glossary")
        st.markdown("""
| English | Ελληνικά |
|---|---|
| Max / Min / Mean temperature | Μέγιστη / Ελάχιστη / Μέση Θερμοκρασία |
| Feels-like temperature | Αισθητή Θερμοκρασία |
| Precipitation / Rainfall | Κατακρημνίσματα / Βροχόπτωση |
| Snowfall | Χιονόπτωση |
| Rain hours | Ώρες Βροχής |
| Evapotranspiration (ET₀) | Εξατμισοδιαπνοή |
| Water balance | Υδατικό Ισοζύγιο |
| Soil moisture | Υγρασία Εδάφους |
| Humidity | Υγρασία Αέρα |
| Vapour pressure deficit (VPD) | Έλλειμμα Ατμών (ΕΑΒ) |
| Wind speed / Wind gusts | Ταχύτητα Ανέμου / Ριπές Ανέμου |
| Solar radiation | Ηλιακή Ακτινοβολία |
| Sunshine / Daylight duration | Ηλιοφάνεια / Διάρκεια Ημέρας |
| Frost days | Παγετώδεις Ημέρες |
| Rainy days | Βροχερές Ημέρες |
| Soil temperature | Θερμοκρασία Εδάφους |
        """)

        st.divider()
        st.subheader("Known limitations for this location")
        st.markdown("""
- **Grid resolution:** The grove coordinates map to a single ERA5 cell covering ~28 km × 28 km.
  Local microclimates (valley cold pools, coastal breezes, elevation differences) are averaged out.
- **Convective rainfall:** Summer thunderstorms in northern Greece are often localised and intense.
  ERA5 tends to spread this rainfall over the grid cell, under-reporting peak intensities at any single point.
- **Soil data:** ERA5 soil moisture uses a generic soil texture map. Results should be interpreted as
  relative changes (wetter/drier) rather than absolute volumetric water content for your specific field.
- **Wind in complex terrain:** The Xanthi region has hills and valleys that channel and accelerate wind
  in ways ERA5 cannot resolve. Local wind exposure may be higher than indicated.
        """)

    else:
        st.subheader("Πηγή δεδομένων")
        st.markdown("""
Όλα τα δεδομένα προέρχονται από το **[Open-Meteo Archive API](https://open-meteo.com/en/docs/historical-weather-api)**,
το οποίο παρέχει δεδομένα **επανανάλυσης ERA5** που παράγονται από το **Ευρωπαϊκό Κέντρο Μεσοπρόθεσμων
Καιρικών Προβλέψεων (ECMWF)**.

Το ERA5 θεωρείται ευρέως ως το πιο ακριβές παγκόσμιο ιστορικό σύνολο καιρικών δεδομένων που διατίθεται
χωρίς εμπορική άδεια. Παράγεται αφομοιώνοντας δισεκατομμύρια παρατηρήσεις — μετεωρολογικούς σταθμούς,
ραδιοβολίδες, αεροσκάφη και δορυφόρους — σε ένα φυσικό ατμοσφαιρικό μοντέλο για τη δημιουργία ενός
χωρικά και χρονικά συνεκτικού αρχείου από το 1940.

| Ιδιότητα | Τιμή |
|---|---|
| Χωρική ανάλυση | ~28 χλμ (0,25°) |
| Χρονική ανάλυση | Ωριαία (συγκεντρωμένη σε ημερήσια εδώ) |
| Καθυστέρηση αρχείου | ~5–7 ημέρες (χρόνος επεξεργασίας μοντέλου) |
| Κάλυψη | 1940 – παρόν |
| Κόστος | Δωρεάν, δεν απαιτείται κλειδί API |
| Άδεια | Υπηρεσία Κλιματικής Αλλαγής Copernicus |
        """)

        st.divider()
        st.subheader("Αναφορά δεικτών")
        st.markdown("""
#### Θερμοκρασία

| Δείκτης | Περιγραφή | Τυπική ακρίβεια έναντι σταθμού |
|---|---|---|
| Μέγ. θερμοκρασία (°C) | Υψηλότερη θερμ. αέρα στα 2 μ. | ±1–2 °C |
| Ελάχ. θερμοκρασία (°C) | Χαμηλότερη θερμ. αέρα στα 2 μ. | ±1–2 °C (ενδέχεται να υποεκτιμά παγετό κοιλάδας) |
| Μέση θερμοκρασία (°C) | Μέσος όρος ωριαίων θερμ. στα 2 μ. | ±1 °C |
| Αισθητή θερμ. μέγ./ελάχ. (°C) | Φαινομενική θερμ. λαμβάνοντας υπόψη άνεμο και υγρασία | ±2–3 °C |

#### Κατακρημνίσματα

| Δείκτης | Περιγραφή | Τυπική ακρίβεια |
|---|---|---|
| Κατακρημνίσματα (mm) | Συνολική βροχή + ισοδύναμο νερού χιονιού | ±20–40% ημερήσια· ±10% μηνιαία |
| Βροχόπτωση (mm) | Μόνο υγρά κατακρημνίσματα | Ίδιο με παραπάνω |
| Χιονόπτωση (cm) | Ισοδύναμο βάθους χιονιού | Λιγότερο αξιόπιστο· ERA5 εξομαλύνει ορογραφικό χιόνι |
| Ώρες βροχής | Ώρες ημέρας με κατακρημνίσματα > 0 | Ποιοτικό· παράγωγο μοντέλου |

#### Εξατμισοδιαπνοή & νερό

| Δείκτης | Περιγραφή | Τυπική ακρίβεια |
|---|---|---|
| ET₀ (mm) | Εξατμισοδιαπνοή αναφοράς FAO-56 Penman-Monteith για χόρτο | ±10–15% |
| Υδατικό ισοζύγιο (mm) | Κατακρημνίσματα − ET₀ | Συνδυασμένο σφάλμα και των δύο εισόδων |
| Υγρασία εδάφους 0–7 cm (m³/m³) | Ογκομετρική περιεκτικότητα νερού, επιφανειακό στρώμα | Τάσεις αξιόπιστες· απόλυτες τιμές εξαρτώνται από τύπο εδάφους |
| Υγρασία εδάφους 7–28 cm (m³/m³) | Στρώμα ζώνης ριζών | Ίδια προειδοποίηση |

#### Ηλιακή ακτινοβολία & υγρασία

| Δείκτης | Περιγραφή | Τυπική ακρίβεια |
|---|---|---|
| Ηλιακή ακτινοβολία (MJ/m²) | Συνολική βραχυκυματική ακτινοβολία στην επιφάνεια | ±5–10% |
| Ώρες ηλιοφάνειας | Ώρες με ακτινοβολία > 120 W/m² | ±0,5 ώρ./ημέρα |
| Υγρασία αέρα μέγ./ελάχ. (%) | Σχετική υγρασία στα 2 μ. | ±5–10% |
| Μέγ. ΕΑΒ (kPa) | Μέγιστο έλλειμμα ατμών· παράγωγο Tmax και RHmin | ±0,1–0,2 kPa |

#### Άνεμος

| Δείκτης | Περιγραφή | Τυπική ακρίβεια |
|---|---|---|
| Μέγ. άνεμος (km/h) | Μέγ. διατηρούμενη ταχύτητα στα 10 μ. | ±15–25%· ERA5 υποεκτιμά σε σύνθετο έδαφος |
| Ριπές ανέμου (km/h) | Μέγ. στιγμιαία ριπή στα 10 μ. | Χαμηλότερη ακρίβεια· ενδεικτικό |
        """)

        st.divider()
        st.subheader("Γλωσσάριο δεικτών Ελληνικά / Αγγλικά")
        st.markdown("""
| Ελληνικά | English |
|---|---|
| Μέγιστη / Ελάχιστη / Μέση Θερμοκρασία | Max / Min / Mean temperature |
| Αισθητή Θερμοκρασία | Feels-like temperature |
| Κατακρημνίσματα / Βροχόπτωση | Precipitation / Rainfall |
| Χιονόπτωση | Snowfall |
| Ώρες Βροχής | Rain hours |
| Εξατμισοδιαπνοή (ET₀) | Evapotranspiration (ET₀) |
| Υδατικό Ισοζύγιο | Water balance |
| Υγρασία Εδάφους | Soil moisture |
| Υγρασία Αέρα | Humidity |
| Έλλειμμα Ατμών (ΕΑΒ) | Vapour pressure deficit (VPD) |
| Ταχύτητα Ανέμου / Ριπές Ανέμου | Wind speed / Wind gusts |
| Ηλιακή Ακτινοβολία | Solar radiation |
| Ηλιοφάνεια / Διάρκεια Ημέρας | Sunshine / Daylight duration |
| Παγετώδεις Ημέρες | Frost days |
| Βροχερές Ημέρες | Rainy days |
| Θερμοκρασία Εδάφους | Soil temperature |
        """)

        st.divider()
        st.subheader("Γνωστοί περιορισμοί για αυτή την τοποθεσία")
        st.markdown("""
- **Ανάλυση πλέγματος:** Οι συντεταγμένες του ελαιώνα αντιστοιχίζονται σε ένα μόνο κελί ERA5 που
  καλύπτει ~28 χλμ × 28 χλμ. Τα τοπικά μικροκλίματα (ψυχρές τσέπες κοιλάδων, θαλάσσιες αύρες,
  διαφορές υψομέτρου) εξομαλύνονται.
- **Συναγωγική βροχόπτωση:** Οι καλοκαιρινές καταιγίδες στη βόρεια Ελλάδα είναι συχνά εντοπισμένες
  και έντονες. Το ERA5 τείνει να κατανέμει τη βροχόπτωση σε ολόκληρο το κελί πλέγματος, υποεκτιμώντας
  τις μέγιστες εντάσεις σε οποιοδήποτε σημείο.
- **Δεδομένα εδάφους:** Η υγρασία εδάφους ERA5 χρησιμοποιεί γενικό χάρτη υφής εδάφους. Τα
  αποτελέσματα πρέπει να ερμηνεύονται ως σχετικές μεταβολές (υγρότερο/ξηρότερο) και όχι ως απόλυτη
  ογκομετρική περιεκτικότητα νερού για το συγκεκριμένο χωράφι σας.
- **Άνεμος σε σύνθετο έδαφος:** Η περιοχή της Ξάνθης έχει λόφους και κοιλάδες που κατευθύνουν και
  επιταχύνουν τον άνεμο με τρόπους που δεν μπορεί να επιλύσει το ERA5. Η τοπική έκθεση στον άνεμο
  μπορεί να είναι υψηλότερη από αυτήν που υποδεικνύεται.
        """)
