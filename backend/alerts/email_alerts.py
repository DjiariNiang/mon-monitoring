from django.core.mail import send_mail, EmailMultiAlternatives
from django.conf import settings
from django.template.loader import render_to_string
from django.utils.html import strip_tags
import logging

logger = logging.getLogger(__name__)

def send_alert_email(alert):
    """
    Envoie un email d'alerte pour un équipement
    
    Args:
        alert: Instance du modèle Alert
    
    Returns:
        bool: True si l'email a été envoyé avec succès
    """
    try:
        subject = f"[ALERTE {alert.severity.upper()}] {alert.device.name}"
        
        # Message HTML
        html_content = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <style>
                body {{ font-family: Arial, sans-serif; line-height: 1.6; color: #333; }}
                .container {{ max-width: 600px; margin: 0 auto; padding: 20px; }}
                .header {{ background-color: #{'#dc3545' if alert.severity == 'critical' else '#ffc107' if alert.severity == 'high' else '#17a2b8'}; 
                           color: white; padding: 20px; text-align: center; border-radius: 5px 5px 0 0; }}
                .content {{ background-color: #f8f9fa; padding: 20px; border-radius: 0 0 5px 5px; }}
                .info-row {{ margin: 10px 0; padding: 10px; background-color: white; border-left: 3px solid #007bff; }}
                .label {{ font-weight: bold; color: #555; }}
                .footer {{ margin-top: 20px; text-align: center; color: #777; font-size: 12px; }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h2>⚠️ Alerte Réseau</h2>
                </div>
                <div class="content">
                    <div class="info-row">
                        <span class="label">Équipement:</span> {alert.device.name}
                    </div>
                    <div class="info-row">
                        <span class="label">Adresse IP:</span> {alert.device.ip_address}
                    </div>
                    <div class="info-row">
                        <span class="label">Type:</span> {alert.device.get_device_type_display()}
                    </div>
                    <div class="info-row">
                        <span class="label">Localisation:</span> {alert.device.location or 'Non spécifiée'}
                    </div>
                    <div class="info-row">
                        <span class="label">Sévérité:</span> {alert.get_severity_display()}
                    </div>
                    <div class="info-row">
                        <span class="label">Message:</span><br>{alert.message}
                    </div>
                    <div class="info-row">
                        <span class="label">Date:</span> {alert.created_at.strftime('%d/%m/%Y %H:%M:%S')}
                    </div>
                </div>
                <div class="footer">
                    <p>Cet email a été généré automatiquement par le système de monitoring réseau.</p>
                </div>
            </div>
        </body>
        </html>
        """
        
        # Version texte brut
        text_content = f"""
        ALERTE RÉSEAU - {alert.get_severity_display()}
        
        Équipement: {alert.device.name}
        Adresse IP: {alert.device.ip_address}
        Type: {alert.device.get_device_type_display()}
        Localisation: {alert.device.location or 'Non spécifiée'}
        Sévérité: {alert.get_severity_display()}
        
        Message: {alert.message}
        
        Date: {alert.created_at.strftime('%d/%m/%Y %H:%M:%S')}
        
        ---
        Cet email a été généré automatiquement par le système de monitoring réseau.
        """
        
        # Créer l'email avec version HTML et texte
        email = EmailMultiAlternatives(
            subject=subject,
            body=text_content,
            from_email=settings.DEFAULT_FROM_EMAIL,
            to=settings.ALERT_EMAIL_RECIPIENTS
        )
        email.attach_alternative(html_content, "text/html")
        email.send()
        
        logger.info(f"Email d'alerte envoyé pour {alert.device.name}")
        return True
        
    except Exception as e:
        logger.error(f"Erreur lors de l'envoi de l'email: {str(e)}")
        return False


def send_recovery_email(device):
    """
    Envoie un email quand un équipement est de nouveau en ligne
    
    Args:
        device: Instance du modèle Device
    
    Returns:
        bool: True si l'email a été envoyé avec succès
    """
    try:
        subject = f"[RÉCUPÉRATION] {device.name} est de nouveau en ligne"
        
        html_content = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <style>
                body {{ font-family: Arial, sans-serif; line-height: 1.6; color: #333; }}
                .container {{ max-width: 600px; margin: 0 auto; padding: 20px; }}
                .header {{ background-color: #28a745; color: white; padding: 20px; text-align: center; border-radius: 5px 5px 0 0; }}
                .content {{ background-color: #f8f9fa; padding: 20px; border-radius: 0 0 5px 5px; }}
                .info-row {{ margin: 10px 0; padding: 10px; background-color: white; border-left: 3px solid #28a745; }}
                .label {{ font-weight: bold; color: #555; }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h2>✅ Récupération Réseau</h2>
                </div>
                <div class="content">
                    <p>L'équipement suivant est de nouveau opérationnel:</p>
                    <div class="info-row">
                        <span class="label">Équipement:</span> {device.name}
                    </div>
                    <div class="info-row">
                        <span class="label">Adresse IP:</span> {device.ip_address}
                    </div>
                    <div class="info-row">
                        <span class="label">Type:</span> {device.get_device_type_display()}
                    </div>
                </div>
            </div>
        </body>
        </html>
        """
        
        text_content = f"""
        RÉCUPÉRATION RÉSEAU
        
        L'équipement suivant est de nouveau opérationnel:
        
        Équipement: {device.name}
        Adresse IP: {device.ip_address}
        Type: {device.get_device_type_display()}
        """
        
        email = EmailMultiAlternatives(
            subject=subject,
            body=text_content,
            from_email=settings.DEFAULT_FROM_EMAIL,
            to=settings.ALERT_EMAIL_RECIPIENTS
        )
        email.attach_alternative(html_content, "text/html")
        email.send()
        
        logger.info(f"Email de récupération envoyé pour {device.name}")
        return True
        
    except Exception as e:
        logger.error(f"Erreur lors de l'envoi de l'email de récupération: {str(e)}")
        return False