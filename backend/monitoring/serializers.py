from rest_framework import serializers
from .models import Device, DeviceStatus, Alert

class DeviceSerializer(serializers.ModelSerializer):
    """Sérialiseur pour les équipements"""
    device_type_display = serializers.CharField(source='get_device_type_display', read_only=True)
    latest_status = serializers.SerializerMethodField()
    
    class Meta:
        model = Device
        fields = ['id', 'name', 'ip_address', 'device_type', 'device_type_display', 
                  'location', 'is_active', 'created_at', 'updated_at', 'latest_status']
        read_only_fields = ['created_at', 'updated_at']
    
    def get_latest_status(self, obj):
        """Récupère le dernier statut de l'équipement"""
        latest = obj.statuses.first()
        if latest:
            return {
                'status': latest.status,
                'response_time': latest.response_time,
                'checked_at': latest.checked_at
            }
        return None


class DeviceStatusSerializer(serializers.ModelSerializer):
    """Sérialiseur pour l'historique des statuts"""
    device_name = serializers.CharField(source='device.name', read_only=True)
    device_ip = serializers.CharField(source='device.ip_address', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    
    class Meta:
        model = DeviceStatus
        fields = ['id', 'device', 'device_name', 'device_ip', 'status', 'status_display',
                  'response_time', 'cpu_usage', 'memory_usage', 'checked_at']
        read_only_fields = ['checked_at']


class AlertSerializer(serializers.ModelSerializer):
    """Sérialiseur pour les alertes"""
    device_name = serializers.CharField(source='device.name', read_only=True)
    device_ip = serializers.CharField(source='device.ip_address', read_only=True)
    severity_display = serializers.CharField(source='get_severity_display', read_only=True)
    
    class Meta:
        model = Alert
        fields = ['id', 'device', 'device_name', 'device_ip', 'severity', 'severity_display',
                  'message', 'is_resolved', 'email_sent', 'created_at', 'resolved_at']
        read_only_fields = ['created_at', 'resolved_at', 'email_sent']