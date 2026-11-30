from django.urls import path
from .views import ClockInView, ClockOutView, MyAttendanceView, AdminAttendanceListView

urlpatterns = [
    path('', AdminAttendanceListView.as_view(), name='admin_attendance_list'),
    path('clock-in/', ClockInView.as_view(), name='clock_in'),
    path('clock-out/', ClockOutView.as_view(), name='clock_out'),
    path('my/', MyAttendanceView.as_view(), name='my_attendance'),
]
