from django.urls import path
from .views import (
    RegisterView, 
    HomeView, 
    AspirationCreateView, 
    MyAspirationsView,
    AspirationDetailView,
    vote_aspirasi,
    SensitiveReportCreateView,
    AdminDashboardView
)

urlpatterns = [
    path('', HomeView.as_view(), name='home'),
    path('dashboard/', AdminDashboardView.as_view(), name='admin-dashboard'),
    path('aspirasi/ajukan/', AspirationCreateView.as_view(), name='aspiration-create'),
    path('aspirasi/saya/', MyAspirationsView.as_view(), name='my-aspirations'),
    path('aspirasi/<int:pk>/', AspirationDetailView.as_view(), name='aspiration-detail'),
    path('aspirasi/<int:aspiration_id>/vote/', vote_aspirasi, name='aspiration-vote'),
    path('laporan-sensitif/ajukan/', SensitiveReportCreateView.as_view(), name='sensitive-report-create'),
    path('register/', RegisterView.as_view(), name='register'),
]