from django.urls import path
from .views import landing, login_view, register_view, logout_view, dashboard,upload_data
from . import views
urlpatterns = [
    path('', landing, name='landing'),
    path('login/', login_view, name='login'),
    path('register/', register_view, name='register'),
    path('logout/', logout_view, name='logout'),
    path('dashboard/', dashboard, name='dashboard'),
     path('upload/', upload_data, name='upload'),
]
from .views import reports, export_excel, export_pdf

urlpatterns += [
    path('reports/', reports, name='reports'),
    path('reports/excel/', export_excel, name='export_excel'),
    path('reports/pdf/', export_pdf, name='export_pdf'),
     path("insights/", views.insights_view, name="insights"),
    path("download-report/", views.download_report, name="download_report"),
    path("alerts/", views.alerts_view, name="alerts"),
]
