import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from cloud import read_cloud_data, read_local_data
from analytics import clean_data, summary_statistics, detect_anomalies, predict_next_temperature

st.set_page_config(page_title="Environmental IoT Monitor", page_icon="🌍", layout="wide")

st.title("🌍 Environmental Monitoring Dashboard")
st.caption("Python virtual sensors • ThingSpeak Cloud • Analytics • Machine Learning")

with st.sidebar:
    st.header("Dashboard controls")
    source = st.radio("Data source", ["ThingSpeak Cloud", "Local CSV backup"])
    results = st.slider("Cloud records to retrieve", 50, 8000, 800)
    refresh = st.button("🔄 Refresh data", use_container_width=True)
    st.divider()
    st.caption("Cloud data is fetched when the app reruns. Use the refresh button after new uploads.")

@st.cache_data(ttl=15)
def load_cloud(n):
    return read_cloud_data(n)

try:
    if source == "ThingSpeak Cloud":
        df = load_cloud(results)
    else:
        df = read_local_data()
except Exception as exc:
    st.error(f"Could not retrieve cloud data: {exc}")
    st.info("Check your channel ID, Read API Key, internet connection and channel privacy.")
    df = pd.DataFrame()

if refresh:
    st.cache_data.clear()
    st.rerun()

df = clean_data(df)
if df.empty:
    st.warning("No readings found yet. Start simulator.py and allow it to upload data.")
    st.code("python simulator.py --count 40 --interval 20")
    st.stop()

latest = df.iloc[-1]
c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("Temperature", f'{latest["temperature"]:.1f} °C')
c2.metric("Humidity", f'{latest["humidity"]:.1f} %')
c3.metric("Pressure", f'{latest["pressure"]:.1f} hPa')
c4.metric("Air Quality (sim.)", f'{latest["aqi"]:.0f} AQI')
c5.metric("Light", f'{latest["light"]:.0f} lux')

st.subheader("Environmental trends")
metric = st.selectbox("Choose measurement", ["temperature", "humidity", "pressure", "aqi", "light"])
units = {"temperature": "°C", "humidity": "%", "pressure": "hPa", "aqi": "simulated AQI", "light": "lux"}
fig = px.line(df, x="created_at", y=metric, markers=True, title=f"{metric.title()} over time")
fig.update_layout(xaxis_title="Time (UTC)", yaxis_title=units[metric], hovermode="x unified")
st.plotly_chart(fig, use_container_width=True)

left, right = st.columns(2)
with left:
    st.subheader("All sensor readings")
    chart = px.line(df, x="created_at", y=["temperature", "humidity"], title="Temperature and humidity")
    st.plotly_chart(chart, use_container_width=True)
with right:
    st.subheader("Pressure and air quality")
    chart2 = px.line(df, x="created_at", y=["pressure", "aqi"], title="Pressure and simulated AQI")
    st.plotly_chart(chart2, use_container_width=True)

st.subheader("Statistical analysis")
stats = summary_statistics(df)
st.dataframe(stats, use_container_width=True)

st.subheader("Environmental threshold checks")
alerts = []
if latest["temperature"] > 35:
    alerts.append("Temperature is above the configured 35 °C demonstration threshold.")
if latest["humidity"] > 80:
    alerts.append("Humidity is above the configured 80% demonstration threshold.")
if latest["aqi"] > 100:
    alerts.append("Simulated AQI is above the configured 100 threshold.")
if alerts:
    for alert in alerts:
        st.warning(alert)
else:
    st.success("No configured threshold alerts for the latest reading.")

st.subheader("Machine-learning anomaly detection")
analyzed = detect_anomalies(df)
anomaly_rows = analyzed[analyzed["anomaly"] == "Anomaly"]
st.write(f"Detected **{len(anomaly_rows)}** potential anomalous readings in the selected dataset.")
if not anomaly_rows.empty:
    st.dataframe(anomaly_rows[["created_at"] + ["temperature", "humidity", "pressure", "aqi", "light", "anomaly"]], use_container_width=True)
else:
    st.caption("No anomalies detected, or there are not enough readings yet.")

st.subheader("Next-sample temperature prediction")
if st.button("Train model and predict next temperature"):
    try:
        prediction, mae = predict_next_temperature(df)
        st.metric("Predicted next temperature", f"{prediction:.2f} °C")
        st.write(f"Test-set mean absolute error: **{mae:.2f} °C**")
        st.caption("This predicts the next simulated sample from the latest sensor values. It is a demonstration model, not a weather forecast.")
    except Exception as exc:
        st.info(str(exc))

st.subheader("Download data")
csv = df.to_csv(index=False).encode("utf-8")
st.download_button("⬇️ Download readings as CSV", csv, "environmental_readings.csv", "text/csv")

st.subheader("Raw data")
st.dataframe(df.tail(100).sort_values("created_at", ascending=False), use_container_width=True)
st.caption(f"Showing {len(df)} valid records. Timestamps are displayed in UTC.")
