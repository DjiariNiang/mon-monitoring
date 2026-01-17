from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

# Configuration de l'API
router = DefaultRouter()
router.register(r'devices', views.DeviceViewSet)
router.register(r'statuses', views.DeviceStatusViewSet)
router.register(r'alerts', views.AlertViewSet)

urlpatterns = [
    # 1. La page d'accueil (Le tableau de bord HTML)
    path('', views.index, name='index'),

    # 2. L'API (accessible via /api/)
    path('api/', include(router.urls)),
]