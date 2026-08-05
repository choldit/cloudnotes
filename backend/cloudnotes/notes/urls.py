from django.urls import path
from rest_framework.routers import DefaultRouter

from .views import LoginView, LogoutView, MeView, MeetingRecordingViewSet, RegisterView, StatsView, health_check


router = DefaultRouter()
router.register('recordings', MeetingRecordingViewSet, basename='recording')

urlpatterns = [
    path('health/', health_check, name='health-check'),
    path('auth/register/', RegisterView.as_view(), name='register'),
    path('auth/login/', LoginView.as_view(), name='login'),
    path('auth/logout/', LogoutView.as_view(), name='logout'),
    path('auth/me/', MeView.as_view(), name='me'),
    path('stats/', StatsView.as_view(), name='stats'),
]

urlpatterns += router.urls