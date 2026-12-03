"""Read channel feeds from ThingSpeak."""
import requests
import pandas as pd

from config import CHANNEL_ID, READ_API_KEY, READ_URL

FIELD_MAP = {
    "field1": "temperature",
    "field2": "humidity",
    "field3": "pressure",
    "field4": "aqi",
    "field5": "light",
}

def read_cloud_data(results: int = 8000) -> pd.DataFrame:
    if not CHANNEL_ID or not READ_URL:
        raise ValueError("Set THINGSPEAK_CHANNEL_ID in your .env file.")
    params = {"results": min(max(int(results), 1), 8000)}
    if READ_API_KEY:
        params["api_key"] = READ_API_KEY

    response = requests.get(READ_URL, params=params, timeout=20)
    response.raise_for_status()
    payload = response.json()
    feeds = payload.get("feeds", [])
    if not feeds:
        return pd.DataFrame()

    df = pd.DataFrame(feeds).rename(columns=FIELD_MAP)
    required = ["temperature", "humidity", "pressure", "aqi", "light"]
    for col in required:
        if col not in df:
            df[col] = pd.NA
        df[col] = pd.to_numeric(df[col], errors="coerce")

    df["created_at"] = pd.to_datetime(df["created_at"], errors="coerce", utc=True)
    df = df.dropna(subset=["created_at"]).sort_values("created_at")
    return df.reset_index(drop=True)

def read_local_data(path="data/environmental_data.csv") -> pd.DataFrame:
    try:
        df = pd.read_csv(path)
    except (FileNotFoundError, pd.errors.EmptyDataError):
        return pd.DataFrame()
    df["created_at"] = pd.to_datetime(df["created_at"], errors="coerce", utc=True)
    for col in ["temperature", "humidity", "pressure", "aqi", "light"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    return df.dropna(subset=["created_at"]).sort_values("created_at").reset_index(drop=True)
