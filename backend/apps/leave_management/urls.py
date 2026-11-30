from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import LeaveRequestViewSet, LeaveTypeListView

router = DefaultRouter()
router.register(r'', LeaveRequestViewSet, basename='leave_request')

urlpatterns = [
    path('types/', LeaveTypeListView.as_view(), name='leave_types'),
    path('', include(router.urls)),
]
