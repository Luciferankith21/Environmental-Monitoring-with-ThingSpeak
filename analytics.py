"""Descriptive analytics, anomaly detection, and short-horizon temperature prediction."""
from pathlib import Path
import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest, RandomForestRegressor
from sklearn.metrics import mean_absolute_error
from sklearn.model_selection import train_test_split

FEATURES = ["temperature", "humidity", "pressure", "aqi", "light"]

def clean_data(df: pd.DataFrame) -> pd.DataFrame:
    if df.empty:
        return df.copy()
    out = df.copy()
    out["created_at"] = pd.to_datetime(out["created_at"], errors="coerce", utc=True)
    for col in FEATURES:
        out[col] = pd.to_numeric(out[col], errors="coerce")
    return out.dropna(subset=["created_at"] + FEATURES).sort_values("created_at").reset_index(drop=True)

def summary_statistics(df: pd.DataFrame) -> pd.DataFrame:
    clean = clean_data(df)
    if clean.empty:
        return pd.DataFrame()
    return clean[FEATURES].agg(["mean", "min", "max", "std"]).T.round(2)

def detect_anomalies(df: pd.DataFrame) -> pd.DataFrame:
    clean = clean_data(df)
    if len(clean) < 12:
        clean["anomaly"] = "Insufficient data"
        return clean
    model = IsolationForest(contamination=0.06, random_state=42)
    labels = model.fit_predict(clean[FEATURES])
    clean["anomaly"] = np.where(labels == -1, "Anomaly", "Normal")
    return clean

def make_supervised(df: pd.DataFrame):
    clean = clean_data(df)
    # Predict the next sample's temperature from the current sample.
    X = clean[FEATURES].iloc[:-1].copy()
    y = clean["temperature"].iloc[1:].copy()
    return X, y

def train_temperature_model(df: pd.DataFrame):
    X, y = make_supervised(df)
    if len(X) < 25:
        raise ValueError(f"At least 26 clean readings are needed; currently have {len(X) + 1}.")
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, shuffle=False
    )
    model = RandomForestRegressor(n_estimators=150, max_depth=8, random_state=42)
    model.fit(X_train, y_train)
    predictions = model.predict(X_test)
    mae = mean_absolute_error(y_test, predictions)
    Path("models").mkdir(exist_ok=True)
    joblib.dump(model, "models/temperature_model.joblib")
    return model, float(mae), X_test, y_test, predictions

def predict_next_temperature(df: pd.DataFrame):
    clean = clean_data(df)
    if len(clean) < 26:
        raise ValueError("Collect at least 26 valid readings before training the model.")
    model, mae, _, _, _ = train_temperature_model(clean)
    prediction = float(model.predict(clean[FEATURES].tail(1))[0])
    return prediction, mae
