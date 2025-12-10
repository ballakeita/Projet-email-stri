"""
Script de test pour le serveur POP3
Permet de tester rapidement les commandes POP3 sans Telnet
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
    
    # Lire la réponse
    response = ""
    while True:
        chunk = sock.recv(4096).decode('utf-8')
        response += chunk
        
        # Vérifier si on a tout reçu
        if '\r\n.\r\n' in response or (not chunk.endswith('\r\n.\r\n') and len(chunk) < 4096):
            break
    
    print(f"<<< {response.strip()}")
    print()
    return response


def test_pop3_basic():
    """
    Test basique du serveur POP3 (Version 3)
    """
    print("=" * 60)
    print("TEST POP3 - Version 3 (Commandes basiques)")
    print("=" * 60)
    print()
    
    try:
        # Connexion au serveur
        print("Connexion au serveur POP3 localhost:1110...")
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.connect(('localhost', 1110))
        
        # Lire le message de bienvenue
        welcome = sock.recv(1024).decode('utf-8')
        print(f"<<< {welcome.strip()}")
        print()
        
        # Test 1: Authentification
        print("--- Test 1: Authentification ---")
        send_command(sock, "USER recipient@example.com")
        send_command(sock, "PASS password")
        
        # Test 2: STAT (statistiques)
        print("--- Test 2: Commande STAT ---")
        send_command(sock, "STAT")
        
        # Test 3: LIST (liste des messages)
        print("--- Test 3: Commande LIST ---")
        send_command(sock, "LIST")
        
        # Test 4: RETR (récupérer un message)
        print("--- Test 4: Commande RETR ---")
        send_command(sock, "RETR 1")
        
        # Test 5: NOOP
        print("--- Test 5: Commande NOOP ---")
        send_command(sock, "NOOP")
        
        # Fermer la connexion
        print("--- Fermeture de la connexion ---")
        send_command(sock, "QUIT")
        
        sock.close()
        
        print("✅ Test POP3 terminé avec succès!")
        
    except ConnectionRefusedError:
        print("❌ ERREUR: Impossible de se connecter au serveur POP3")
        print("   Assurez-vous que le serveur est démarré (python src/main.py)")
    except Exception as e:
        print(f"❌ ERREUR: {e}")


def test_pop3_delete():
    """
    Test de la suppression de messages (Version 4)
    """
    print("\n" + "=" * 60)
    print("TEST POP3 - Suppression de messages (DELE)")
    print("=" * 60)
    print()
    
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.connect(('localhost', 1110))
        
        # Lire le message de bienvenue
        welcome = sock.recv(1024).decode('utf-8')
        print(f"<<< {welcome.strip()}")
        print()
        
        # Authentification
        send_command(sock, "USER recipient@example.com")
        send_command(sock, "PASS password")
        
        # Lister les messages
        print("--- Messages avant suppression ---")
        send_command(sock, "LIST")
        
        # Marquer un message pour suppression
        print("--- Marquer le message 1 pour suppression ---")
        send_command(sock, "DELE 1")
        
        # Annuler avec RSET
        print("--- Annuler la suppression avec RSET ---")
        send_command(sock, "RSET")
        
        # Vérifier que le message est toujours là
        print("--- Vérifier que le message est toujours là ---")
        send_command(sock, "LIST")
        
        # Fermer (les suppressions ne seront pas appliquées)
        send_command(sock, "QUIT")
        sock.close()
        
        print("✅ Test de suppression terminé avec succès!")
        
    except Exception as e:
        print(f"❌ ERREUR: {e}")


def test_pop3_multiple_users():
    """
    Test avec plusieurs utilisateurs
    """
    print("\n" + "=" * 60)
    print("TEST POP3 - Plusieurs utilisateurs")
    print("=" * 60)
    print()
    
    users = ["user1@example.com", "user2@example.com", "user3@example.com"]
    
    for user in users:
        print(f"\n--- Test pour {user} ---")
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.connect(('localhost', 1110))
            
            # Lire le message de bienvenue
            sock.recv(1024)
            
            # Authentification
            send_command(sock, f"USER {user}")
            send_command(sock, "PASS password")
            
            # Statistiques
            send_command(sock, "STAT")
            
            # Fermer
            send_command(sock, "QUIT")
            sock.close()
            
        except Exception as e:
            print(f"❌ ERREUR pour {user}: {e}")
    
    print("\n✅ Test multi-utilisateurs terminé!")


def test_pop3_error_cases():
    """
    Test des cas d'erreur
    """
    print("\n" + "=" * 60)
    print("TEST POP3 - Gestion des erreurs")
    print("=" * 60)
    print()
    
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.connect(('localhost', 1110))
        
        # Lire le message de bienvenue
        welcome = sock.recv(1024).decode('utf-8')
        print(f"<<< {welcome.strip()}")
        print()
        
        # Test 1: STAT sans authentification
        print("--- Test 1: STAT sans authentification (doit échouer) ---")
        send_command(sock, "STAT")
        
        # Test 2: PASS sans USER
        print("--- Test 2: PASS sans USER (doit échouer) ---")
        send_command(sock, "PASS test")
        
        # Authentification correcte
        send_command(sock, "USER recipient@example.com")
        send_command(sock, "PASS password")
        
        # Test 3: RETR avec un numéro invalide
        print("--- Test 3: RETR avec numéro invalide ---")
        send_command(sock, "RETR 9999")
        
        # Test 4: Commande invalide
        print("--- Test 4: Commande invalide ---")
        send_command(sock, "INVALID")
        
        send_command(sock, "QUIT")
        sock.close()
        
        print("✅ Test de gestion d'erreurs terminé!")
        
    except Exception as e:
        print(f"❌ ERREUR: {e}")


if __name__ == "__main__":
    print("\n🧪 SUITE DE TESTS POP3\n")
    print("NOTE: Assurez-vous d'avoir des emails dans les boîtes mail")
    print("      (exécutez test_smtp.py d'abord si nécessaire)\n")
    
    # Exécuter tous les tests
    test_pop3_basic()
    time.sleep(1)
    
    test_pop3_delete()
    time.sleep(1)
    
    test_pop3_multiple_users()
    time.sleep(1)
    
    test_pop3_error_cases()
    
    print("\n" + "=" * 60)
    print("Tous les tests sont terminés!")
    print("=" * 60)
