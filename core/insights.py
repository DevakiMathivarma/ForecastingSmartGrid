import pandas as pd

RATE_PER_UNIT = 6
EMISSION_FACTOR = 0.82
BUILDING_AREA = 1000  # sqft (can be dynamic later)

def build_insights(df, date_col, value_col):
    df = df.copy()
    df[date_col] = pd.to_datetime(df[date_col])

    # JSON-safe time keys
    df["day"] = df[date_col].dt.strftime("%Y-%m-%d")
    df["month"] = df[date_col].dt.strftime("%Y-%m")
    df["year"] = df[date_col].dt.year.astype(str)

    day = df.groupby("day")[value_col].sum().to_dict()
    month = df.groupby("month")[value_col].sum().to_dict()
    year = df.groupby("year")[value_col].sum().to_dict()

    total = df[value_col].sum()
    avg = df[value_col].mean()
    peak = df[value_col].max()

    cost = round(total * RATE_PER_UNIT, 2)
    carbon = round(total * EMISSION_FACTOR, 2)

    energy_intensity = round(total / BUILDING_AREA, 1)

    efficiency = max(0, min(100, 100 - ((peak / avg) * 10)))

    ai_text = (
        "High peak demand detected. Load shifting is recommended."
        if peak > avg * 1.6 else
        "Moderate peak usage observed. Optimization can reduce cost."
        if peak > avg * 1.3 else
        "Consumption pattern is stable and energy-efficient."
    )

    return {
        "series": {"day": day, "month": month, "year": year},
        "summary": {
            "avg_usage": round(avg, 2),
            "peak_usage": round(peak, 2),
            "total_cost": cost,
            "carbon": carbon,
            "energy_intensity": energy_intensity,
            "efficiency": round(efficiency, 1),
        },
        "ai_text": ai_text,
    }
