import time
import subprocess
import platform
from django.core.management.base import BaseCommand
from django.core.mail import send_mail
from django.conf import settings
from monitoring.models import Device, DeviceStatus, Alert

class Command(BaseCommand):
    help = 'Surveille le réseau GNS3'

    def handle(self, *args, **kwargs):
        print("📡 LE SCANNER EST ACTIVÉ ! (Ne fermez pas cette fenêtre)")

        while True:
            # 1. On récupère tous les équipements actifs de la base de données
            equipements = Device.objects.filter(is_active=True)

            for equipement in equipements:
                # 2. On essaie de faire un PING
                reponse = self.ping(equipement.ip_address)
                
                # 3. On note le résultat
                status_actuel = 'online' if reponse else 'offline'
                
                print(f"Testing {equipement.name} ({equipement.ip_address}) -> {status_actuel}")

                # Enregistrer dans l'historique
                DeviceStatus.objects.create(
                    device=equipement,
                    status=status_actuel
                )

                # 4. ALERTE : Si c'est hors ligne
                if status_actuel == 'offline':
                    # On vérifie si une alerte existe déjà pour ne pas spammer
                    alerte_existe = Alert.objects.filter(device=equipement, is_resolved=False).exists()
                    
                    if not alerte_existe:
                        print(f"🚨 ALERTE : {equipement.name} est tombé ! Envoi mail...")
                        self.envoyer_alerte(equipement)

            # 5. On attend 10 secondes avant de recommencer
            time.sleep(10)

    def ping(self, ip):
        """Fait un ping vers l'IP"""
        param = '-n' if platform.system().lower() == 'windows' else '-c'
        # Envoie 1 seul ping, attend max 1 seconde
        commande = ['ping', param, '1', '-w', '1000', ip]
        return subprocess.call(commande, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL) == 0

    def envoyer_alerte(self, equipement):
        """Crée l'alerte et envoie le mail"""
        # Créer dans la base de données
        Alert.objects.create(
            device=equipement,
            severity='critical',
            message=f"L'équipement {equipement.name} ne répond plus.",
            email_sent=True
        )
        
        # Envoyer le mail réel
        try:
            send_mail(
                subject=f"URGENT: {equipement.name} est HORS LIGNE",
                message=f"L'équipement {equipement.name} ({equipement.ip_address}) ne répond plus au ping.",
                from_email=settings.EMAIL_HOST_USER,
                recipient_list=['23055@supnum.mr'], # <--- MODIFIEZ ICI POUR LE TEST RAPIDE
                fail_silently=False,
            )
            print("✅ Mail envoyé avec succès.")
        except Exception as e:
            print(f"❌ Erreur mail: {e}")