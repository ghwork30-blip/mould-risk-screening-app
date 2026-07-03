import pandas as pd
import streamlit as st

st.set_page_config(page_title="Mould Risk Screening App", layout="wide")

st.title("Indoor Environmental Mould-Risk Screening")
st.write(
    "Fast proof-of-concept app using indoor temperature and relative humidity "
    "to flag possible mould-risk conditions."
)

DATA_URL = "https://archive.ics.uci.edu/static/public/374/appliances%2Benergy%2Bprediction.zip"

@st.cache_data(show_spinner=True)
def load_data():
    df = pd.read_csv(DATA_URL, compression="zip", parse_dates=["date"])
    keep_cols = ["date"] + [f"T{i}" for i in range(1, 10)] + [f"RH_{i}" for i in range(1, 10)]
    return df[keep_cols].copy()

df = load_data()

st.sidebar.header("Risk Thresholds")
humidity_threshold = st.sidebar.slider("Relative humidity threshold (%)", 50, 90, 70)
min_temp = st.sidebar.slider("Minimum indoor temperature (°C)", 0, 30, 15)
max_temp = st.sidebar.slider("Maximum indoor temperature (°C)", 10, 40, 30)

rooms = [str(i) for i in range(1, 10)]

for r in rooms:
    df[f"risk_{r}"] = (
        (df[f"RH_{r}"] >= humidity_threshold)
        & (df[f"T{r}"].between(min_temp, max_temp))
    )

risk_cols = [f"risk_{r}" for r in rooms]
df["mould_risk_rooms"] = df[risk_cols].sum(axis=1)
df["mould_risk_flag"] = df["mould_risk_rooms"] > 0

total_rows = len(df)
risk_rows = int(df["mould_risk_flag"].sum())
risk_percent = risk_rows / total_rows * 100

col1, col2, col3 = st.columns(3)
col1.metric("Total sensor readings", f"{total_rows:,}")
col2.metric("Risk readings", f"{risk_rows:,}")
col3.metric("Risk percentage", f"{risk_percent:.1f}%")

st.subheader("Risk Summary Over Time")
frequency = st.radio("Chart aggregation", ["Hourly", "Daily"], horizontal=True)
rule = "h" if frequency == "Hourly" else "D"

summary = (
    df.set_index("date")["mould_risk_flag"]
    .resample(rule)
    .mean()
    .mul(100)
    .rename("risk_percentage")
    .reset_index()
)

st.line_chart(summary, x="date", y="risk_percentage")
st.caption("The chart shows the percentage of readings flagged as potential risk in each selected time period.")

st.subheader("Rows Flagged as Potential Risk")
risk_table = df.loc[
    df["mould_risk_flag"],
    ["date", "mould_risk_rooms"] + risk_cols
].head(200)

st.dataframe(risk_table, use_container_width=True, height=300)

csv = df[["date", "mould_risk_rooms", "mould_risk_flag"] + risk_cols].to_csv(index=False)
st.download_button(
    "Download full risk results as CSV",
    data=csv,
    file_name="mould_risk_results.csv",
    mime="text/csv"
)

st.subheader("Interpretation")
st.write(
    "A risk flag means at least one room had relative humidity above the selected "
    "threshold while the temperature was within the selected indoor range. This is "
    "a screening tool only, not a certified mould prediction model."
)
