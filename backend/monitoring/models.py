from django.db import models
from django.utils import timezone

class Device(models.Model):
    """Modèle pour les équipements réseau"""
    DEVICE_TYPES = [
        ('router', 'Routeur'),
        ('switch', 'Switch'),
        ('server', 'Serveur'),
        ('firewall', 'Pare-feu'),
        ('access_point', 'Point d\'accès'),
    ]
    
    name = models.CharField(max_length=100, verbose_name="Nom de l'équipement")
    ip_address = models.GenericIPAddressField(verbose_name="Adresse IP")
    device_type = models.CharField(max_length=20, choices=DEVICE_TYPES, verbose_name="Type")
    location = models.CharField(max_length=200, blank=True, verbose_name="Localisation")
    is_active = models.BooleanField(default=True, verbose_name="Actif")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Équipement"
        verbose_name_plural = "Équipements"
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.name} ({self.ip_address})"


class DeviceStatus(models.Model):
    """Historique des statuts des équipements"""
    STATUS_CHOICES = [
        ('online', 'En ligne'),
        ('offline', 'Hors ligne'),
        ('warning', 'Avertissement'),
    ]
    
    device = models.ForeignKey(Device, on_delete=models.CASCADE, related_name='statuses')
    status = models.CharField(max_length=10, choices=STATUS_CHOICES)
    response_time = models.FloatField(null=True, blank=True, verbose_name="Temps de réponse (ms)")
    cpu_usage = models.FloatField(null=True, blank=True, verbose_name="Utilisation CPU (%)")
    memory_usage = models.FloatField(null=True, blank=True, verbose_name="Utilisation Mémoire (%)")
    checked_at = models.DateTimeField(default=timezone.now)
    
    class Meta:
        verbose_name = "Statut"
        verbose_name_plural = "Statuts"
        ordering = ['-checked_at']
    
    def __str__(self):
        return f"{self.device.name} - {self.status} - {self.checked_at}"


class Alert(models.Model):
    """Modèle pour les alertes"""
    SEVERITY_LEVELS = [
        ('low', 'Faible'),
        ('medium', 'Moyen'),
        ('high', 'Élevé'),
        ('critical', 'Critique'),
    ]
    
    device = models.ForeignKey(Device, on_delete=models.CASCADE, related_name='alerts')
    severity = models.CharField(max_length=10, choices=SEVERITY_LEVELS)
    message = models.TextField(verbose_name="Message")
    is_resolved = models.BooleanField(default=False, verbose_name="Résolu")
    email_sent = models.BooleanField(default=False, verbose_name="Email envoyé")
    created_at = models.DateTimeField(auto_now_add=True)
    resolved_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        verbose_name = "Alerte"
        verbose_name_plural = "Alertes"
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.device.name} - {self.severity} - {self.created_at}"
    
    def resolve(self):
        """Marquer l'alerte comme résolue"""
        self.is_resolved = True
        self.resolved_at = timezone.now()
        self.save()