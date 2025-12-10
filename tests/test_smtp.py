"""
Script de test pour le serveur SMTP
Permet de tester rapidement les commandes SMTP sans Telnet
"""

import socket
import time


def send_command(sock, command):
    """
    Envoie une commande et affiche la réponse
    
    Args:
        sock: Socket connecté
        command (str): Commande à envoyer
    """
    print(f">>> {command}")
    sock.sendall(f"{command}\r\n".encode('utf-8'))
    time.sleep(0.1)
    
    response = sock.recv(4096).decode('utf-8')
    print(f"<<< {response.strip()}")
    print()
    return response


def test_smtp_basic():
    """
    Test basique du serveur SMTP (Version 1)
    """
    print("=" * 60)
    print("TEST SMTP - Version 1 (Commandes basiques)")
    print("=" * 60)
    print()
    
    try:
        # Connexion au serveur
        print("Connexion au serveur SMTP localhost:2525...")
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.connect(('localhost', 2525))
        
        # Lire le message de bienvenue
        welcome = sock.recv(1024).decode('utf-8')
        print(f"<<< {welcome.strip()}")
        print()
        
        # Test 1: Envoi d'un email simple
        print("--- Test 1: Envoi d'un email simple ---")
        send_command(sock, "MAIL FROM:<sender@example.com>")
        send_command(sock, "RCPT TO:<recipient@example.com>")
        send_command(sock, "DATA")
        
        # Envoyer le contenu
        email_data = """Subject: Test Email
From: sender@example.com
To: recipient@example.com
Date: Tue, 10 Dec 2025 14:30:00 +0100

Ceci est un email de test envoyé depuis le script de test.

Cordialement,
Le testeur automatique"""
        
        for line in email_data.split('\n'):
            sock.sendall(f"{line}\r\n".encode('utf-8'))
        
        send_command(sock, ".")
        
        # Test 2: RSET (reset)
        print("--- Test 2: Commande RSET ---")
        send_command(sock, "MAIL FROM:<another@example.com>")
        send_command(sock, "RSET")
        
        # Test 3: NOOP
        print("--- Test 3: Commande NOOP ---")
        send_command(sock, "NOOP")
        
        # Fermer la connexion
        print("--- Fermeture de la connexion ---")
        send_command(sock, "QUIT")
        
        sock.close()
        
        print("✅ Test SMTP terminé avec succès!")
        
    except ConnectionRefusedError:
        print("❌ ERREUR: Impossible de se connecter au serveur SMTP")
        print("   Assurez-vous que le serveur est démarré (python src/main.py)")
    except Exception as e:
        print(f"❌ ERREUR: {e}")


def test_smtp_multiple_recipients():
    """
    Test avec plusieurs destinataires
    """
    print("\n" + "=" * 60)
    print("TEST SMTP - Plusieurs destinataires")
    print("=" * 60)
    print()
    
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.connect(('localhost', 2525))
        
        # Lire le message de bienvenue
        welcome = sock.recv(1024).decode('utf-8')
        print(f"<<< {welcome.strip()}")
        print()
        
        # Envoyer à plusieurs destinataires
        send_command(sock, "MAIL FROM:<sender@example.com>")
        send_command(sock, "RCPT TO:<user1@example.com>")
        send_command(sock, "RCPT TO:<user2@example.com>")
        send_command(sock, "RCPT TO:<user3@example.com>")
        send_command(sock, "DATA")
        
        email_data = """Subject: Message pour plusieurs utilisateurs
From: sender@example.com

Ceci est un message envoyé à plusieurs destinataires.
"""
        
        for line in email_data.split('\n'):
            sock.sendall(f"{line}\r\n".encode('utf-8'))
        
        send_command(sock, ".")
        send_command(sock, "QUIT")
        
        sock.close()
        
        print("✅ Test multi-destinataires terminé avec succès!")
        
    except Exception as e:
        print(f"❌ ERREUR: {e}")


def test_smtp_error_cases():
    """
    Test des cas d'erreur
    """
    print("\n" + "=" * 60)
    print("TEST SMTP - Gestion des erreurs")
    print("=" * 60)
    print()
    
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.connect(('localhost', 2525))
        
        # Lire le message de bienvenue
        welcome = sock.recv(1024).decode('utf-8')
        print(f"<<< {welcome.strip()}")
        print()
        
        # Test 1: DATA sans MAIL FROM
        print("--- Test 1: DATA sans MAIL FROM (doit échouer) ---")
        send_command(sock, "DATA")
        
        # Test 2: RCPT sans MAIL FROM
        print("--- Test 2: RCPT sans MAIL FROM (doit échouer) ---")
        send_command(sock, "RCPT TO:<test@example.com>")
        
        # Test 3: Commande invalide
        print("--- Test 3: Commande invalide ---")
        send_command(sock, "INVALID COMMAND")
        
        send_command(sock, "QUIT")
        sock.close()
        
        print("✅ Test de gestion d'erreurs terminé!")
        
    except Exception as e:
        print(f"❌ ERREUR: {e}")


if __name__ == "__main__":
    print("\n🧪 SUITE DE TESTS SMTP\n")
    
    # Exécuter tous les tests
    test_smtp_basic()
    time.sleep(1)
    
    test_smtp_multiple_recipients()
    time.sleep(1)
    
    test_smtp_error_cases()
    
    print("\n" + "=" * 60)
    print("Tous les tests sont terminés!")
    print("Vérifiez le dossier 'mailboxes/' pour voir les emails créés")
    print("=" * 60)
