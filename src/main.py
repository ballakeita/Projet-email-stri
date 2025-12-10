"""
MailBox Server - Point d'entrée principal
Lance les serveurs SMTP et POP3
"""

import threading
import sys
from pathlib import Path

# Ajouter le répertoire src au path
sys.path.insert(0, str(Path(__file__).parent))

from protocols.smtp_server import SMTPServer
from protocols.pop3_server import POP3Server
import config


def print_banner():
    """Affiche la bannière de démarrage"""
    banner = """
    ╔═══════════════════════════════════════════╗
    ║        📧 MailBox Server v1.0            ║
    ║   Serveur SMTP/POP3 - Projet IUT         ║
    ╚═══════════════════════════════════════════╝
    """
    print(banner)
    print(f"    Configuration:")
    print(f"    - SMTP: {config.SMTP_HOST}:{config.SMTP_PORT}")
    print(f"    - POP3: {config.POP3_HOST}:{config.POP3_PORT}")
    print(f"    - Stockage: {config.MAILBOXES_DIR}")
    print()


def main():
    """
    Fonction principale - Lance les deux serveurs
    """
    # Créer les répertoires nécessaires
    config.ensure_directories()
    
    # Afficher la bannière
    print_banner()
    
    # Créer les instances des serveurs
    smtp_server = SMTPServer()
    pop3_server = POP3Server()
    
    # Lancer SMTP dans un thread séparé
    smtp_thread = threading.Thread(target=smtp_server.start, name="SMTP-Thread")
    smtp_thread.daemon = True
    smtp_thread.start()
    
    # Lancer POP3 dans un thread séparé
    pop3_thread = threading.Thread(target=pop3_server.start, name="POP3-Thread")
    pop3_thread.daemon = True
    pop3_thread.start()
    
    print("✅ Serveurs démarrés avec succès!")
    print("Appuyez sur Ctrl+C pour arrêter...\n")
    
    try:
        # Garder le programme en vie
        smtp_thread.join()
        pop3_thread.join()
    except KeyboardInterrupt:
        print("\n\n🛑 Arrêt des serveurs en cours...")
        smtp_server.stop()
        pop3_server.stop()
        print("✅ Serveurs arrêtés proprement. Au revoir!")


if __name__ == "__main__":
    main()
