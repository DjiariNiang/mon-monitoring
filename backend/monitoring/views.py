from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.db.models import Count, Q
from django.utils import timezone
from datetime import timedelta
from .models import Device, DeviceStatus, Alert
from .serializers import DeviceSerializer, DeviceStatusSerializer, AlertSerializer
from django.shortcuts import render
import logging

logger = logging.getLogger(__name__)

def index(request):
    # Django va chercher automatiquement dans templates/monitoring/index.html
    return render(request, 'monitoring/index.html')

class DeviceViewSet(viewsets.ModelViewSet):
    """ViewSet pour la gestion des équipements"""
    queryset = Device.objects.all()
    serializer_class = DeviceSerializer
    
    @action(detail=False, methods=['get'])
    def dashboard_stats(self, request):
        """Retourne les statistiques pour le tableau de bord (Compatible SQLite)"""
        # 1. Compter le total des appareils actifs
        total_devices = Device.objects.filter(is_active=True).count()
        
        # 2. Compter les statuts manuellement (pour éviter l'erreur DISTINCT ON de SQLite)
        devices = Device.objects.filter(is_active=True)
        online = 0
        offline = 0
        warning = 0
        
        for device in devices:
            # On prend le tout dernier statut de cet équipement
            last_status = DeviceStatus.objects.filter(device=device).order_by('-checked_at').first()
            if last_status:
                if last_status.status == 'online':
                    online += 1
                elif last_status.status == 'offline':
                    offline += 1
                elif last_status.status == 'warning':
                    warning += 1
        
        # 3. Compter les alertes actives
        active_alerts = Alert.objects.filter(is_resolved=False).count()
        
        return Response({
            'total_devices': total_devices,
            'online': online,
            'offline': offline,
            'warning': warning,
            'active_alerts': active_alerts
        })
    
    @action(detail=True, methods=['post'])
    def check_now(self, request, pk=None):
        """Vérifie immédiatement un équipement"""
        # Note: Assurez-vous que le module alerts existe bien
        # Si vous n'avez pas encore le fichier alerts/network_checker.py, 
        # cette fonction plantera si on l'appelle.
        try:
            from alerts.network_checker import check_device_status
            
            device = self.get_object()
            result = check_device_status(device)
            
            status_obj = DeviceStatus.objects.create(
                device=device,
                status=result['status'],
                response_time=result['response_time']
            )
            
            return Response({
                'status': result['status'],
                'response_time': result['response_time'],
                'message': result['message']
            })
        except ImportError:
            return Response(
                {'error': 'Module de vérification non trouvé'}, 
                status=status.HTTP_501_NOT_IMPLEMENTED
            )


class DeviceStatusViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet pour l'historique des statuts"""
    queryset = DeviceStatus.objects.all()
    serializer_class = DeviceStatusSerializer
    
    def get_queryset(self):
        queryset = DeviceStatus.objects.all()
        
        device_id = self.request.query_params.get('device', None)
        if device_id:
            queryset = queryset.filter(device_id=device_id)
        
        hours = self.request.query_params.get('hours', None)
        if hours:
            start_time = timezone.now() - timedelta(hours=int(hours))
            queryset = queryset.filter(checked_at__gte=start_time)
        
        return queryset.order_by('-checked_at')


class AlertViewSet(viewsets.ModelViewSet):
    """ViewSet pour la gestion des alertes"""
    queryset = Alert.objects.all()
    serializer_class = AlertSerializer
    
    def get_queryset(self):
        queryset = Alert.objects.all()
        
        unresolved = self.request.query_params.get('unresolved', None)
        if unresolved and unresolved.lower() == 'true':
            queryset = queryset.filter(is_resolved=False)
        
        device_id = self.request.query_params.get('device', None)
        if device_id:
            queryset = queryset.filter(device_id=device_id)
        
        return queryset.order_by('-created_at')
    
    @action(detail=True, methods=['post'])
    def resolve(self, request, pk=None):
        """Marquer une alerte comme résolue"""
        alert = self.get_object()
        alert.resolve()
        
        return Response({
            'status': 'resolved',
            'resolved_at': alert.resolved_at
        })
    
    @action(detail=False, methods=['get'])
    def recent(self, request):
        """Retourne les alertes récentes (dernières 24h)"""
        start_time = timezone.now() - timedelta(hours=24)
        alerts = Alert.objects.filter(created_at__gte=start_time).order_by('-created_at')
        serializer = self.get_serializer(alerts, many=True)
        return Response(serializer.data)