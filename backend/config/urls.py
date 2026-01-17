from django.contrib import admin
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from monitoring.views import DeviceViewSet, DeviceStatusViewSet, AlertViewSet

router = DefaultRouter()
router.register(r'devices', DeviceViewSet)
router.register(r'status', DeviceStatusViewSet)
router.register(r'alerts', AlertViewSet)

urlpatterns = [
    path('admin/', admin.site.urls),
    
    # C'est cette ligne qui manquait ! 
    # Elle dit : "Pour la page d'accueil (vide), va voir dans monitoring"
    path('', include('monitoring.urls')), 
]