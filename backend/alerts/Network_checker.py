import logging
from ping3 import ping
from datetime import datetime, timedelta
from django.utils import timezone
import socket

logger = logging.getLogger(__name__)

def check_device_status(device):
    """
    Vérifie le statut d'un équipement réseau via ping
    
    Args:
        device: Instance du modèle Device
    
    Returns:
        dict: Dictionnaire contenant le statut et le temps de réponse
    """
    try:
        # Ping l'équipement (timeout de 5 secondes)
        response_time = ping(device.ip_address, timeout=5)
        
        if response_time is None:
            return {
                'status': 'offline',
                'response_time': None,
                'message': f"L'équipement {device.name} ne répond pas au ping"
            }
        elif response_time is False:
            return {
                'status': 'offline',
                'response_time': None,
                'message': f"Erreur lors du ping de {device.name}"
            }
        else:
            # Convertir en millisecondes
            response_ms = response_time * 1000
            
            # Déterminer le statut selon le temps de réponse
            if response_ms > 500:
                status = 'warning'
                message = f"Temps de réponse élevé pour {device.name}: {response_ms:.2f}ms"
            else:
                status = 'online'
                message = f"{device.name} est en ligne"
            
            return {
                'status': status,
                'response_time': response_ms,
                'message': message
            }
            
    except Exception as e:
        logger.error(f"Erreur lors de la vérification de {device.name}: {str(e)}")
        return {
            'status': 'offline',
            'response_time': None,
            'message': f"Erreur: {str(e)}"
        }


def check_port(ip_address, port, timeout=3):
    """
    Vérifie si un port spécifique est ouvert
    
    Args:
        ip_address: Adresse IP à vérifier
        port: Numéro du port
        timeout: Timeout en secondes
    
    Returns:
        bool: True si le port est ouvert
    """
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(timeout)
        result = sock.connect_ex((ip_address, port))
        sock.close()
        return result == 0
    except Exception as e:
        logger.error(f"Erreur lors de la vérification du port {port} sur {ip_address}: {str(e)}")
        return False


def monitor_all_devices():
    """
    Fonction principale pour monitorer tous les équipements actifs
    Cette fonction doit être appelée périodiquement (via cron ou task scheduler)
    
    Returns:
        dict: Résumé du monitoring
    """
    from monitoring.models import Device, DeviceStatus, Alert
    from .email_alerts import send_alert_email, send_recovery_email
    
    devices = Device.objects.filter(is_active=True)
    results = {
        'total': devices.count(),
        'online': 0,
        'offline': 0,
        'warning': 0,
        'alerts_created': 0
    }
    
    for device in devices:
        # Vérifier le statut
        check_result = check_device_status(device)
        
        # Créer un enregistrement de statut
        status = DeviceStatus.objects.create(
            device=device,
            status=check_result['status'],
            response_time=check_result['response_time']
        )
        
        # Mettre à jour les compteurs
        results[check_result['status']] += 1
        
        # Vérifier s'il faut créer une alerte
        previous_status = DeviceStatus.objects.filter(
            device=device
        ).exclude(id=status.id).first()
        
        # Si l'équipement passe de online à offline
        if check_result['status'] == 'offline':
            # Vérifier s'il n'y a pas déjà une alerte non résolue récente
            recent_alert = Alert.objects.filter(
                device=device,
                is_resolved=False,
                created_at__gte=timezone.now() - timedelta(hours=1)
            ).first()
            
            if not recent_alert:
                # Créer une nouvelle alerte
                alert = Alert.objects.create(
                    device=device,
                    severity='critical',
                    message=check_result['message']
                )
                
                # Envoyer l'email
                if send_alert_email(alert):
                    alert.email_sent = True
                    alert.save()
                
                results['alerts_created'] += 1
                logger.warning(f"Alerte créée pour {device.name}")
        
        # Si l'équipement revient en ligne après avoir été offline
        elif check_result['status'] == 'online' and previous_status and previous_status.status == 'offline':
            # Résoudre les alertes ouvertes
            open_alerts = Alert.objects.filter(
                device=device,
                is_resolved=False
            )
            for alert in open_alerts:
                alert.resolve()
            
            # Envoyer un email de récupération
            send_recovery_email(device)
            logger.info(f"{device.name} est revenu en ligne")
        
        # Si temps de réponse élevé (warning)
        elif check_result['status'] == 'warning':
            recent_alert = Alert.objects.filter(
                device=device,
                is_resolved=False,
                severity='medium',
                created_at__gte=timezone.now() - timedelta(hours=2)
            ).first()
            
            if not recent_alert:
                alert = Alert.objects.create(
                    device=device,
                    severity='medium',
                    message=check_result['message']
                )
                
                if send_alert_email(alert):
                    alert.email_sent = True
                    alert.save()
                
                results['alerts_created'] += 1
    
    logger.info(f"Monitoring terminé: {results}")
    return results