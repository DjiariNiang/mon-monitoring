#!/usr/bin/env python
"""
Script de monitoring automatique
À exécuter périodiquement via cron ou planificateur de tâches Windows

Usage:
    python run_monitoring.py

Pour automatiser sous Linux (crontab -e):
    */5 * * * * cd /chemin/vers/projet && python run_monitoring.py

Pour automatiser sous Windows (Planificateur de tâches):
    Créer une tâche qui exécute ce script toutes les 5 minutes
"""

import os
import sys
import django
from pathlib import Path

# Configurer Django
BASE_DIR = Path(__file__).resolve().parent
sys.path.append(str(BASE_DIR))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from alerts.network_checker import monitor_all_devices
import logging

# Configuration du logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('monitoring.log'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)

def main():
    """Fonction principale du script de monitoring"""
    logger.info("=" * 50)
    logger.info("Démarrage du monitoring des équipements réseau")
    logger.info("=" * 50)
    
    try:
        results = monitor_all_devices()
        
        logger.info(f"Monitoring terminé avec succès:")
        logger.info(f"  - Total d'équipements: {results['total']}")
        logger.info(f"  - En ligne: {results['online']}")
        logger.info(f"  - Hors ligne: {results['offline']}")
        logger.info(f"  - Avertissements: {results['warning']}")
        logger.info(f"  - Alertes créées: {results['alerts_created']}")
        
        return 0
        
    except Exception as e:
        logger.error(f"Erreur lors du monitoring: {str(e)}", exc_info=True)
        return 1

if __name__ == '__main__':
    exit_code = main()
    sys.exit(exit_code)