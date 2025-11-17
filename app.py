#!/usr/bin/env python3
"""
Application EXPAT - Exemple simple
"""
import time
import logging
from datetime import datetime

# Configuration du logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def main():
    """Fonction principale de l'application"""
    logger.info("Démarrage de l'application EXPAT")

    counter = 0
    while True:
        counter += 1
        logger.info(f"Application en cours d'exécution - Compteur: {counter} - {datetime.now()}")
        time.sleep(10)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        logger.info("Arrêt de l'application demandé")
    except Exception as e:
        logger.error(f"Erreur: {e}", exc_info=True)
