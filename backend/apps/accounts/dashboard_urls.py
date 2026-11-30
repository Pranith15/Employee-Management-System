from django.urls import path
from .dashboard_views import AdminDashboardStatsView, EmployeeDashboardStatsView

urlpatterns = [
    path('admin/', AdminDashboardStatsView.as_view(), name='admin_dashboard_stats'),
    path('employee/', EmployeeDashboardStatsView.as_view(), name='employee_dashboard_stats'),
]
