from django.shortcuts import render

def landing(request):
    return render(request, 'landing.html')

# login register
from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib import messages
from django.contrib.auth.decorators import login_required

def login_view(request):
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")

        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            return redirect('dashboard')
        else:
            messages.error(request, "Invalid username or password")

    return render(request, "login.html")


def register_view(request):
    if request.method == "POST":
        username = request.POST.get("username")
        email = request.POST.get("email")
        password = request.POST.get("password")
        confirm = request.POST.get("confirm")

        if password != confirm:
            messages.error(request, "Passwords do not match")
            return redirect('register')

        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already exists")
            return redirect('register')

        User.objects.create_user(username=username, email=email, password=password)
        messages.success(request, "Account created successfully")
        return redirect('login')

    return render(request, "register.html")


def logout_view(request):
    logout(request)
    return redirect('landing')

import json

from .ml_engine import (
    load_forecast,
    detect_peak_load,
    user_insights,
    detect_anomalies,
    cost_prediction,
    renewable_forecast,
    carbon_footprint
)
from .ml_engine import historical_comparison, seasonal_comparison
from .ml_engine import generate_alerts

import os
import json
import pandas as pd

from django.shortcuts import render, redirect
from django.conf import settings

from .ml_engine import (
    load_forecast,
    detect_peak_load,
    user_insights,
    detect_anomalies,
    cost_prediction,
    renewable_forecast,
    carbon_footprint,
    historical_comparison,
    seasonal_comparison,
    generate_alerts
)

from .models import AnalysisHistory

def dashboard(request):
    if not request.user.is_authenticated:
        return redirect('login')

    context = {}

    try:
        # ✅ Get uploaded file from session
        file_path = request.session.get('uploaded_file')

        if not file_path or not os.path.exists(file_path):
            return render(request, "dashboard.html", context)

        # 📊 Read file
        if file_path.endswith(".csv"):
            df = pd.read_csv(file_path)
        elif file_path.endswith(".xlsx"):
            df = pd.read_excel(file_path)
        else:
            return render(request, "dashboard.html", context)

        # 🔢 Select numeric column
        numeric_cols = df.select_dtypes(include="number").columns
        if len(numeric_cols) == 0:
            return render(request, "dashboard.html", context)

        series = df[numeric_cols[0]].dropna()

        # =========================
        # CHART DATA
        # =========================
        chart_data = {
            "labels": list(range(1, min(len(series), 15) + 1)),
            "values": series.head(15).tolist(),
        }

        # =========================
        # ANALYTICS / ML
        # =========================
        forecast = load_forecast(series)
        peak_idx, peak_vals = detect_peak_load(series)
        anomaly_idx, anomaly_vals = detect_anomalies(series)

        cost = cost_prediction(series)
        carbon = carbon_footprint(series)

        history = historical_comparison(series)
        seasonal = seasonal_comparison(series)
        alerts = generate_alerts(series, peak_vals, anomaly_vals, cost)

        # =========================
        # EXTRA CONTEXT FOR ADVANCED CHART
        # =========================
        avg_usage = float(series.mean())
        rate_per_unit = 6              # ₹ per kWh
        emission_factor = 0.82         # kg CO₂ per kWh

        # =========================
        # FINAL CONTEXT
        # =========================
        context = {
            "chart_data": json.dumps(chart_data),

            # KPI
            "forecast": forecast[:10],
            "peaks": peak_vals,
            "anomalies": anomaly_vals,
            "cost": cost,
            "carbon": carbon,

            # Comparisons
            "history": history,
            "seasonal": seasonal,

            # Alerts
            "alerts": alerts,

            # 🔥 Required for upgraded line chart
            "avg_usage": avg_usage,
            "rate_per_unit": rate_per_unit,
            "emission_factor": emission_factor,
            "forecast_line": forecast[:5],
        }

    except Exception as e:
        print("Dashboard Error:", e)

    return render(request, "dashboard.html", context)




# file uploading
import pandas as pd
from django.shortcuts import render, redirect
from django.contrib import messages
from django.core.files.storage import FileSystemStorage
from django.conf import settings
import os

def upload_data(request):
    if not request.user.is_authenticated:
        return redirect('login')

    preview = None
    columns = None

    if request.method == "POST" and request.FILES.get("data_file"):
        file = request.FILES["data_file"]
        ext = file.name.split('.')[-1].lower()

        if ext not in ['csv', 'xlsx']:
            messages.error(request, "Only CSV or Excel files are supported")
            return redirect('upload')

        fs = FileSystemStorage(location=settings.MEDIA_ROOT)
        filename = fs.save(file.name, file)
        file_path = os.path.join(settings.MEDIA_ROOT, filename)

        # ✅ STORE FILE PATH FOR DASHBOARD
        request.session['uploaded_file'] = file_path

        try:
            if ext == 'csv':
                df = pd.read_csv(file_path)
            else:
                df = pd.read_excel(file_path)

            if df.empty:
                messages.error(request, "Uploaded file is empty")
                return redirect('upload')

            columns = df.columns.tolist()
            preview = df.head(10).values.tolist()

            messages.success(request, "File uploaded successfully. Preview shown below.")

        except Exception as e:
            messages.error(request, f"File processing error: {e}")

    return render(request, "upload.html", {
        "preview": preview,
        "columns": columns
    })






from django.http import HttpResponse
from openpyxl import Workbook
from reportlab.platypus import SimpleDocTemplate, Paragraph
from reportlab.lib.styles import getSampleStyleSheet

def reports(request):
    if not request.user.is_authenticated:
        return redirect('login')

    history = AnalysisHistory.objects.filter(user=request.user).order_by('-created_at')
    return render(request, "reports.html", {"history": history})

def export_excel(request):
    wb = Workbook()
    ws = wb.active
    ws.title = "SmartGrid Report"

    ws.append(["Date", "Total Usage", "Cost", "Carbon Impact"])

    records = AnalysisHistory.objects.filter(user=request.user)
    for r in records:
        ws.append([
            r.created_at.strftime("%Y-%m-%d %H:%M"),
            r.total_usage,
            r.estimated_cost,
            r.carbon_impact
        ])

    response = HttpResponse(
        content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )
    response["Content-Disposition"] = "attachment; filename=smartgrid_report.xlsx"
    wb.save(response)
    return response

def export_pdf(request):
    response = HttpResponse(content_type="application/pdf")
    response["Content-Disposition"] = "attachment; filename=smartgrid_report.pdf"

    doc = SimpleDocTemplate(response)
    styles = getSampleStyleSheet()
    content = []

    content.append(Paragraph("<b>SmartGrid AI Report</b>", styles["Title"]))

    records = AnalysisHistory.objects.filter(user=request.user)
    for r in records:
        content.append(
            Paragraph(
                f"Date: {r.created_at}<br/>"
                f"Total Usage: {r.total_usage} kWh<br/>"
                f"Cost: ₹{r.estimated_cost}<br/>"
                f"Carbon Impact: {r.carbon_impact} kg CO₂<br/><br/>",
                styles["Normal"]
            )
        )

    doc.build(content)
    return response


import os
import json
import pandas as pd
from django.shortcuts import render
from django.http import HttpResponse
from .insights import build_insights
import json
import os
import pandas as pd
from django.shortcuts import render
   # wherever you saved it
from .insights import build_insights
import pandas as pd, json, os
from django.shortcuts import render, redirect
from django.http import HttpResponse
# views.py
import pandas as pd
from django.shortcuts import render
from .ml_engine import (
    load_forecast,
    detect_peak_load,
    detect_anomalies,
    cost_prediction,
    carbon_footprint,
    historical_comparison,
    seasonal_comparison
)
from .insights import build_insights
import os
import pandas as pd
from django.shortcuts import render, redirect
import os
import json
import pandas as pd
from django.shortcuts import render, redirect

import os, json
import pandas as pd
from django.shortcuts import render, redirect


def insights_view(request):
    if not request.user.is_authenticated:
        return redirect("login")

    file_path = request.session.get("uploaded_file")
    if not file_path or not os.path.exists(file_path):
        return render(request, "insights.html", {"no_data": True})

    # -----------------------
    # LOAD DATA
    # -----------------------
    df = pd.read_csv(file_path) if file_path.endswith(".csv") else pd.read_excel(file_path)

    DATE_COL = df.columns[0]
    VALUE_COL = df.select_dtypes(include="number").columns[0]

    df[DATE_COL] = pd.to_datetime(df[DATE_COL])
    df = df.sort_values(DATE_COL)

    # -----------------------
    # AGGREGATIONS (USAGE)
    # -----------------------
    day_usage = df.groupby(df[DATE_COL].dt.hour)[VALUE_COL].sum().round(2)
    month_usage = df.groupby(df[DATE_COL].dt.day)[VALUE_COL].sum().round(2)
    year_usage = df.groupby(df[DATE_COL].dt.month)[VALUE_COL].sum().round(2)

    # -----------------------
    # CONSTANTS
    # -----------------------
    rate_per_unit = 6        # ₹ / kWh
    emission_factor = 0.82  # kg CO₂ / kWh

    # -----------------------
    # COST SERIES (IMPORTANT FIX)
    # -----------------------
    day_cost = (day_usage * rate_per_unit).round(2)
    month_cost = (month_usage * rate_per_unit).round(2)
    year_cost = (year_usage * rate_per_unit).round(2)

    # -----------------------
    # CARBON SERIES
    # -----------------------
    day_carbon = (day_usage * emission_factor).round(2)
    month_carbon = (month_usage * emission_factor).round(2)
    year_carbon = (year_usage * emission_factor).round(2)

    # -----------------------
    # KPIs
    # -----------------------
    total_usage = round(df[VALUE_COL].sum(), 2)
    avg_usage = round(df[VALUE_COL].mean(), 2)

    total_cost = round(total_usage * rate_per_unit, 2)
    total_carbon = round(total_usage * emission_factor, 2)

    # -----------------------
    # APPLIANCE SPLIT
    # -----------------------
    appliances = {
        "Heating & AC": round(total_usage * 0.30, 2),
        "EV Charge": round(total_usage * 0.20, 2),
        "Plug Loads": round(total_usage * 0.18, 2),
        "Refrigeration": round(total_usage * 0.15, 2),
        "Lighting": round(total_usage * 0.10, 2),
        "Others": round(total_usage * 0.07, 2),
    }

    # -----------------------
    # CONTEXT (JS-READY)
    # -----------------------
    context = {
        # USAGE
        "day": json.dumps(day_usage.to_dict()),
        "month": json.dumps(month_usage.to_dict()),
        "year": json.dumps(year_usage.to_dict()),

        # COST (FIXED)
        "day_cost": json.dumps(day_cost.to_dict()),
        "month_cost": json.dumps(month_cost.to_dict()),
        "year_cost": json.dumps(year_cost.to_dict()),

        # CARBON
        "day_carbon": json.dumps(day_carbon.to_dict()),
        "month_carbon": json.dumps(month_carbon.to_dict()),
        "year_carbon": json.dumps(year_carbon.to_dict()),

        # APPLIANCES
        "appliances": json.dumps(appliances),

        # KPIs
        "total_usage": total_usage,
        "avg_usage": avg_usage,
        "cost": total_cost,
        "carbon": total_carbon,
    }

    return render(request, "insights.html", context)





from django.http import HttpResponse
import os
import pandas as pd

def download_report(request):
    if not request.user.is_authenticated:
        return redirect("login")

    file_path = request.session.get("uploaded_file")

    if not file_path or not os.path.exists(file_path):
        return HttpResponse("No uploaded data found to generate report.")

    # Load uploaded data
    df = pd.read_csv(file_path) if file_path.endswith(".csv") else pd.read_excel(file_path)

    # Create CSV response
    response = HttpResponse(content_type="text/csv")
    response["Content-Disposition"] = 'attachment; filename="smartgrid_insights_report.csv"'

    df.to_csv(response, index=False)
    return response



import os, json, pandas as pd
from django.shortcuts import render, redirect
from .ml_engine import (
    detect_peak_load,
    detect_anomalies,
    cost_prediction,
    carbon_footprint,
    load_forecast,
    historical_comparison,
    generate_alerts
)
import os
import pandas as pd
from django.shortcuts import render, redirect
from .ml_engine import (
    detect_peak_load,
    detect_anomalies,
    cost_prediction,
    historical_comparison,
)
# core/views.py
import os
import json
import pandas as pd
from django.shortcuts import render, redirect
from .ml_engine import (
    detect_peak_load,
    detect_anomalies,
    cost_prediction,
    carbon_footprint,
    historical_comparison
)
def alerts_view(request):
    file_path = request.session.get("uploaded_file")
    if not file_path:
        return redirect("dashboard")

    df = pd.read_csv(file_path)
    usage = df.select_dtypes(include="number").iloc[:,0]

    alerts = []
    aid = 1

    # Peak load
    if (usage > usage.mean() + usage.std()).any():
        alerts.append({
            "id": aid,
            "level": "warning",
            "icon": "⚡",
            "title": "Peak Load Detected",
            "summary": "High peak demand causing grid stress.",
            "reasons": [
                "Multiple intervals exceeded average consumption",
                "Usage concentrated during peak hours"
            ],
            "actions": [
                "Shift heavy usage to off-peak hours",
                "Avoid simultaneous appliance usage"
            ]
        })
        aid += 1

    # Cost
    cost = usage.sum() * 6
    if cost > 1500:
        alerts.append({
            "id": aid,
            "level": "info",
            "icon": "💰",
            "title": "High Cost Alert",
            "summary": "Electricity cost exceeded safe threshold.",
            "reasons": [
                "Sustained high consumption",
                "Peak-hour usage increased tariff impact"
            ],
            "actions": [
                "Reduce usage during peak tariff hours",
                "Optimize appliance schedules"
            ]
        })
        aid += 1

    # Anomaly
    if usage.max() > usage.mean() * 1.6:
        alerts.append({
            "id": aid,
            "level": "danger",
            "icon": "🚨",
            "title": "Anomaly Detected",
            "summary": "Unusual electricity usage observed.",
            "reasons": [
                "Sudden spike beyond normal usage pattern",
                "Possible faulty appliance or abnormal behavior"
            ],
            "actions": [
                "Inspect high-load appliances",
                "Monitor usage for next cycles"
            ]
        })

    return render(request, "alerts.html", {
        "alerts": alerts,
        "alerts_json": json.dumps(alerts)
    })


def logout_view(request):
    logout(request)
    return redirect('landing')