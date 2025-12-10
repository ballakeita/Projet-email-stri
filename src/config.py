"""
Configuration du serveur MailBox
Contient tous les paramètres configurables du serveur SMTP/POP3
"""

import os
from pathlib import Path

# Chemins du projet
BASE_DIR = Path(__file__).parent.parent
MAILBOXES_DIR = BASE_DIR / "mailboxes"
LOGS_DIR = BASE_DIR / "logs"

# Configuration SMTP
SMTP_HOST = "127.0.0.1"
SMTP_PORT = 2525
SMTP_MAX_CONNECTIONS = 10
SMTP_TIMEOUT = 300  # secondes

# Configuration POP3
POP3_HOST = "127.0.0.1"
POP3_PORT = 1110
POP3_MAX_CONNECTIONS = 10
POP3_TIMEOUT = 600  # secondes

# Configuration générale
SERVER_NAME = "MailBox Server"
SERVER_VERSION = "1.0.0"
DEBUG_MODE = True

# Domaine par défaut
DEFAULT_DOMAIN = "stri.fr"

# Utilisateurs de l'équipe
TEAM_USERS = ["papou", "yves", "aminata", "salia", "abdel"]

# Taille maximale d'un email (en octets)
MAX_EMAIL_SIZE = 10 * 1024 * 1024  # 10 MB

# Format de date pour les emails
DATE_FORMAT = "%a, %d %b %Y %H:%M:%S %z"

# Authentification (Version 4)
AUTH_REQUIRED = False
DEFAULT_PASSWORD = "password"  # Pour les tests uniquement

# Logging
LOG_LEVEL = "INFO"  # DEBUG, INFO, WARNING, ERROR
LOG_TO_FILE = True
LOG_FILE = LOGS_DIR / "server.log"


def ensure_directories():
    """Crée les répertoires nécessaires s'ils n'existent pas"""
    MAILBOXES_DIR.mkdir(exist_ok=True)
    LOGS_DIR.mkdir(exist_ok=True)


def get_mailbox_path(email_address):
    """
    Retourne le chemin vers la boîte mail d'un utilisateur
    
    Args:
        email_address (str): Adresse email de l'utilisateur
        
    Returns:
        Path: Chemin vers le répertoire de la boîte mail
    """
    # Nettoyer l'adresse email pour créer un nom de dossier valide
    safe_name = email_address.replace("<", "").replace(">", "").strip()
    mailbox_path = MAILBOXES_DIR / safe_name
    mailbox_path.mkdir(exist_ok=True)
    return mailbox_path


if __name__ == "__main__":
    # Test de configuration
    ensure_directories()
    print(f"Configuration chargée pour {SERVER_NAME} v{SERVER_VERSION}")
    print(f"Répertoire des boîtes mail : {MAILBOXES_DIR}")
    print(f"SMTP: {SMTP_HOST}:{SMTP_PORT}")
    print(f"POP3: {POP3_HOST}:{POP3_PORT}")
