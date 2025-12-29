import numpy as np
import pandas as pd

from sklearn.ensemble import IsolationForest
from sklearn.cluster import KMeans
from sklearn.linear_model import LinearRegression

from statsmodels.tsa.statespace.sarimax import SARIMAX

def load_forecast(series, steps=24):
    series = series.dropna()

    model = SARIMAX(series, order=(1,1,1), seasonal_order=(1,1,1,24))
    model_fit = model.fit(disp=False)

    forecast = model_fit.forecast(steps=steps)
    return forecast.tolist()


def detect_peak_load(series):
    threshold = series.mean() + series.std()
    peaks = series[series > threshold]
    return peaks.index.tolist(), peaks.values.tolist()


def user_insights(series):
    X = series.values.reshape(-1, 1)

    kmeans = KMeans(n_clusters=3, random_state=42)
    clusters = kmeans.fit_predict(X)

    return clusters.tolist()


def detect_anomalies(series):
    X = series.values.reshape(-1, 1)

    model = IsolationForest(contamination=0.05, random_state=42)
    preds = model.fit_predict(X)

    anomalies = series[preds == -1]
    return anomalies.index.tolist(), anomalies.values.tolist()


def cost_prediction(series, rate_per_unit=6):
    total_units = series.sum()
    estimated_cost = total_units * rate_per_unit
    return round(estimated_cost, 2)


def renewable_forecast(series):
    renewable_share = series * 0.3  # assume 30% renewable
    return renewable_share.tolist()


def carbon_footprint(series):
    emission_factor = 0.82  # kg CO2 per kWh
    emissions = series.sum() * emission_factor
    return round(emissions, 2)


def historical_comparison(series):
    n = len(series)
    mid = n // 2

    past = series.iloc[:mid]
    present = series.iloc[mid:]

    past_avg = past.mean()
    present_avg = present.mean()

    change_percent = ((present_avg - past_avg) / past_avg) * 100 if past_avg != 0 else 0

    trend = "Increasing" if change_percent > 5 else "Decreasing" if change_percent < -5 else "Stable"

    return {
        "past_avg": round(past_avg, 2),
        "present_avg": round(present_avg, 2),
        "change_percent": round(change_percent, 2),
        "trend": trend
    }

def seasonal_comparison(series):
    chunks = np.array_split(series, 4)

    seasonal_avg = {
        "Season 1": round(chunks[0].mean(), 2),
        "Season 2": round(chunks[1].mean(), 2),
        "Season 3": round(chunks[2].mean(), 2),
        "Season 4": round(chunks[3].mean(), 2),
    }

    return seasonal_avg


def generate_alerts(series, peaks, anomalies, cost, cost_limit=1500):
    alerts = []

    # Peak load alert
    if len(peaks) > 0:
        alerts.append({
            "type": "peak",
            "level": "warning",
            "message": "High peak load detected. Grid stress possible during peak hours."
        })

    # Anomaly alert
    if len(anomalies) > 0:
        alerts.append({
            "type": "anomaly",
            "level": "danger",
            "message": "Unusual energy usage detected. Possible fault or abnormal behavior."
        })

    # Cost alert
    if cost > cost_limit:
        alerts.append({
            "type": "cost",
            "level": "info",
            "message": f"Estimated electricity cost exceeded ₹{cost_limit}. Consider reducing usage."
        })

    if not alerts:
        alerts.append({
            "type": "normal",
            "level": "success",
            "message": "No alerts detected. System operating normally."
        })

    return alerts

