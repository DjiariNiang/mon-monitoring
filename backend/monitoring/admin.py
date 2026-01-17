from django.contrib import admin
from .models import Device, DeviceStatus, Alert

@admin.register(Device)
class DeviceAdmin(admin.ModelAdmin):
    """Configuration de l'interface admin pour les équipements"""
    list_display = ['name', 'ip_address', 'device_type', 'location', 'is_active', 'created_at']
    list_filter = ['device_type', 'is_active', 'created_at']
    search_fields = ['name', 'ip_address', 'location']
    list_editable = ['is_active']
    ordering = ['-created_at']
    date_hierarchy = 'created_at'
    
    fieldsets = (
        ('Informations principales', {
            'fields': ('name', 'ip_address', 'device_type')
        }),
        ('Détails', {
            'fields': ('location', 'is_active')
        }),
        ('Dates', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    readonly_fields = ['created_at', 'updated_at']


@admin.register(DeviceStatus)
class DeviceStatusAdmin(admin.ModelAdmin):
    """Configuration de l'interface admin pour les statuts"""
    list_display = ['device', 'status', 'response_time', 'cpu_usage', 'memory_usage', 'checked_at']
    list_filter = ['status', 'checked_at']
    search_fields = ['device__name', 'device__ip_address']
    ordering = ['-checked_at']
    date_hierarchy = 'checked_at'
    
    readonly_fields = ['device', 'status', 'response_time', 'cpu_usage', 'memory_usage', 'checked_at']
    
    def has_add_permission(self, request):
        """Empêcher l'ajout manuel de statuts"""
        return False
    
    def has_change_permission(self, request, obj=None):
        """Empêcher la modification manuelle de statuts"""
        return False


@admin.register(Alert)
class AlertAdmin(admin.ModelAdmin):
    """Configuration de l'interface admin pour les alertes"""
    list_display = ['device', 'severity', 'message_short', 'is_resolved', 'email_sent', 'created_at']
    list_filter = ['severity', 'is_resolved', 'email_sent', 'created_at']
    search_fields = ['device__name', 'message']
    ordering = ['-created_at']
    date_hierarchy = 'created_at'
    
    fieldsets = (
        ('Alerte', {
            'fields': ('device', 'severity', 'message')
        }),
        ('Statut', {
            'fields': ('is_resolved', 'email_sent', 'resolved_at')
        }),
        ('Dates', {
            'fields': ('created_at',),
            'classes': ('collapse',)
        }),
    )
    
    readonly_fields = ['created_at', 'resolved_at', 'email_sent']
    
    actions = ['mark_as_resolved']
    
    def message_short(self, obj):
        """Afficher un extrait du message"""
        return obj.message[:50] + '...' if len(obj.message) > 50 else obj.message
    message_short.short_description = 'Message'
    
    def mark_as_resolved(self, request, queryset):
        """Action pour résoudre plusieurs alertes"""
        count = 0
        for alert in queryset:
            if not alert.is_resolved:
                alert.resolve()
                count += 1
        self.message_user(request, f'{count} alerte(s) résolue(s).')
    mark_as_resolved.short_description = 'Marquer comme résolu'