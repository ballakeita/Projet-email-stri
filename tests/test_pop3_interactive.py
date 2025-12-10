"""
Script de test INTERACTIF pour le serveur POP3
Permet de consulter vos emails de manière interactive
"""

import socket
import time


def print_header():
    """Affiche l'en-tête du programme"""
    print("=" * 70)
    print("📬 TEST POP3 INTERACTIF - Serveur MailBox (stri.fr)")
    print("=" * 70)
    print()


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


def get_user_choice(prompt, options):
    """
    Affiche un menu et récupère le choix de l'utilisateur
    
    Args:
        prompt (str): Message à afficher
        options (list): Liste des options
    
    Returns:
        str: Option choisie
    """
    print(f"\n{prompt}")
    for i, option in enumerate(options, 1):
        print(f"  {i}. {option}")
    
    while True:
        try:
            choice = input("\nVotre choix (numéro) : ").strip()
            index = int(choice) - 1
            if 0 <= index < len(options):
                return options[index]
            else:
                print("❌ Choix invalide, réessayez.")
        except (ValueError, KeyboardInterrupt):
            print("\n❌ Entrée invalide.")


def parse_stat_response(response):
    """
    Parse la réponse de STAT
    
    Returns:
        tuple: (nombre_messages, taille_totale)
    """
    if response.startswith("+OK"):
        parts = response.split()
        if len(parts) >= 3:
            return int(parts[1]), int(parts[2])
    return 0, 0


def parse_list_response(response):
    """
    Parse la réponse de LIST
    
    Returns:
        list: Liste des (numéro, taille) des messages
    """
    messages = []
    lines = response.split('\r\n')
    
    for line in lines[1:]:  # Ignorer la première ligne (+OK)
        if line == '.' or not line:
            break
        parts = line.split()
        if len(parts) >= 2:
            try:
                messages.append((int(parts[0]), int(parts[1])))
            except ValueError:
                continue
    
    return messages


def test_pop3_interactive():
    """
    Test interactif du serveur POP3
    """
    print_header()
    
    # Liste des utilisateurs disponibles
    users = ["papou", "yves", "aminata", "salia", "abdel"]
    domain = "stri.fr"
    
    try:
        # Connexion au serveur
        print("🔌 Connexion au serveur POP3 localhost:1110...")
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.connect(('localhost', 1110))
        
        # Lire le message de bienvenue
        welcome = sock.recv(1024).decode('utf-8')
        print(f"<<< {welcome.strip()}")
        print()
        
        # Authentification
        print("\n" + "=" * 70)
        print("🔐 AUTHENTIFICATION")
        print("=" * 70)
        
        user_choice = input("\n1. Choisir un utilisateur de l'équipe\n2. Saisir une autre adresse\n\nVotre choix : ").strip()
        
        if user_choice == "1":
            username = get_user_choice("Quel utilisateur ?", users)
            username = f"{username}@{domain}"
        else:
            username = input("Nom d'utilisateur (adresse email) : ").strip()
        
        password = input("Mot de passe : ").strip()
        if not password:
            password = "password"
        
        # Envoyer USER et PASS
        response = send_command(sock, f"USER {username}")
        if not response.startswith("+OK"):
            print("❌ Erreur d'authentification (USER)")
            sock.close()
            return
        
        response = send_command(sock, f"PASS {password}")
        if not response.startswith("+OK"):
            print("❌ Erreur d'authentification (PASS)")
            sock.close()
            return
        
        print("✅ Authentification réussie !")
        
        # Menu principal
        while True:
            print("\n" + "=" * 70)
            print("📬 BOÎTE MAIL - " + username)
            print("=" * 70)
            print("\nQue voulez-vous faire ?")
            print("  1. Voir les statistiques (STAT)")
            print("  2. Lister les messages (LIST)")
            print("  3. Lire un message (RETR)")
            print("  4. Marquer un message pour suppression (DELE)")
            print("  5. Annuler les suppressions (RSET)")
            print("  6. Quitter")
            
            action = input("\nVotre choix : ").strip()
            
            if action == "1":
                # STAT
                print("\n📊 Statistiques de la boîte mail...")
                response = send_command(sock, "STAT")
                count, size = parse_stat_response(response)
                print(f"📧 Vous avez {count} message(s) ({size} octets)")
            
            elif action == "2":
                # LIST
                print("\n📋 Liste des messages...")
                response = send_command(sock, "LIST")
                messages = parse_list_response(response)
                
                if not messages:
                    print("📭 Aucun message dans la boîte mail")
                else:
                    print("\n" + "-" * 50)
                    print(f"{'N°':<5} {'Taille':<15}")
                    print("-" * 50)
                    for num, size in messages:
                        print(f"{num:<5} {size} octets")
                    print("-" * 50)
            
            elif action == "3":
                # RETR
                msg_num = input("\n📧 Numéro du message à lire : ").strip()
                try:
                    msg_num = int(msg_num)
                    print(f"\n📖 Lecture du message {msg_num}...")
                    print("=" * 70)
                    response = send_command(sock, f"RETR {msg_num}")
                    
                    if response.startswith("+OK"):
                        # Extraire et afficher le contenu
                        lines = response.split('\r\n')
                        for line in lines[1:]:  # Ignorer la première ligne
                            if line == '.':
                                break
                            # Retirer le byte stuffing (double point)
                            if line.startswith('..'):
                                line = line[1:]
                            print(line)
                        print("=" * 70)
                    else:
                        print("❌ Message introuvable")
                
                except ValueError:
                    print("❌ Numéro invalide")
            
            elif action == "4":
                # DELE
                msg_num = input("\n🗑️  Numéro du message à supprimer : ").strip()
                try:
                    msg_num = int(msg_num)
                    response = send_command(sock, f"DELE {msg_num}")
                    if response.startswith("+OK"):
                        print(f"✅ Message {msg_num} marqué pour suppression")
                        print("   (La suppression sera effective à la déconnexion)")
                    else:
                        print("❌ Impossible de supprimer le message")
                except ValueError:
                    print("❌ Numéro invalide")
            
            elif action == "5":
                # RSET
                print("\n🔄 Annulation des suppressions...")
                response = send_command(sock, "RSET")
                if response.startswith("+OK"):
                    print("✅ Toutes les suppressions ont été annulées")
            
            elif action == "6":
                # QUIT
                print("\n👋 Déconnexion...")
                send_command(sock, "QUIT")
                sock.close()
                print("✅ Session terminée")
                break
            
            else:
                print("❌ Choix invalide")
        
    except ConnectionRefusedError:
        print("\n❌ ERREUR: Impossible de se connecter au serveur POP3")
        print("   Assurez-vous que le serveur est démarré :")
        print("   python src/main.py")
    except KeyboardInterrupt:
        print("\n\n❌ Test interrompu par l'utilisateur.")
        try:
            send_command(sock, "QUIT")
            sock.close()
        except:
            pass
    except Exception as e:
        print(f"\n❌ ERREUR: {e}")


def quick_test():
    """
    Test rapide - Affiche les emails de Papou
    """
    print_header()
    print("⚡ MODE RAPIDE - Consultation de la boîte mail de papou@stri.fr\n")
    
    try:
        # Connexion
        print("🔌 Connexion au serveur POP3 localhost:1110...")
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.connect(('localhost', 1110))
        sock.recv(1024)  # Lire le welcome
        
        # Authentification
        print("🔐 Authentification...")
        send_command(sock, "USER papou@stri.fr")
        send_command(sock, "PASS password")
        
        # Statistiques
        print("📊 Statistiques...")
        response = send_command(sock, "STAT")
        count, size = parse_stat_response(response)
        print(f"📧 {count} message(s) dans la boîte mail ({size} octets)")
        
        # Liste
        if count > 0:
            print("\n📋 Liste des messages...")
            response = send_command(sock, "LIST")
            messages = parse_list_response(response)
            
            print("\n" + "-" * 50)
            for num, size in messages:
                print(f"Message {num}: {size} octets")
            print("-" * 50)
            
            # Lire le premier message
            if messages:
                print(f"\n📖 Contenu du premier message :")
                print("=" * 70)
                response = send_command(sock, "RETR 1")
                lines = response.split('\r\n')
                for line in lines[1:]:
                    if line == '.':
                        break
                    if line.startswith('..'):
                        line = line[1:]
                    print(line)
                print("=" * 70)
        else:
            print("\n📭 Aucun message dans la boîte mail")
            print("   Envoyez d'abord un email avec : python tests/test_smtp_interactive.py")
        
        # Quitter
        send_command(sock, "QUIT")
        sock.close()
        
    except Exception as e:
        print(f"❌ ERREUR: {e}")


if __name__ == "__main__":
    print("\n🧪 TEST POP3 AVEC DOMAINE STRI.FR\n")
    print("Choisissez un mode :")
    print("  1. Mode interactif (consultation détaillée)")
    print("  2. Mode rapide (affichage rapide des emails)")
    print("  3. Quitter")
    
    choice = input("\nVotre choix : ").strip()
    
    if choice == "1":
        test_pop3_interactive()
    elif choice == "2":
        quick_test()
    else:
        print("Au revoir !")
