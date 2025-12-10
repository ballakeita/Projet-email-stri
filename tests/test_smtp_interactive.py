"""
Script de test INTERACTIF pour le serveur SMTP
Permet de saisir vos propres messages personnalisés
"""

import socket
import time
from datetime import datetime


def print_header():
    """Affiche l'en-tête du programme"""
    print("=" * 70)
    print("📧 TEST SMTP INTERACTIF - Serveur MailBox (stri.fr)")
    print("=" * 70)
    print()


def send_command(sock, command, wait_response=True):
    """
    Envoie une commande et affiche la réponse
    
    Args:
        sock: Socket connecté
        command (str): Commande à envoyer
        wait_response (bool): Attendre une réponse
    """
    print(f">>> {command}")
    sock.sendall(f"{command}\r\n".encode('utf-8'))
    
    if wait_response:
        time.sleep(0.1)
        response = sock.recv(4096).decode('utf-8')
        print(f"<<< {response.strip()}")
        return response
    return ""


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


def get_multiline_input(prompt):
    """
    Récupère une saisie multi-lignes
    
    Args:
        prompt (str): Message à afficher
    
    Returns:
        str: Texte saisi
    """
    print(f"\n{prompt}")
    print("(Tapez une ligne vide pour terminer)")
    print("-" * 50)
    
    lines = []
    while True:
        try:
            line = input()
            if line == "":
                break
            lines.append(line)
        except KeyboardInterrupt:
            print("\n❌ Annulé")
            return None
    
    return "\n".join(lines)


def test_smtp_interactive():
    """
    Test interactif du serveur SMTP
    """
    print_header()
    
    # Liste des utilisateurs disponibles
    users = ["papou", "yves", "aminata", "salia", "abdel"]
    domain = "stri.fr"
    
    try:
        # Connexion au serveur
        print("🔌 Connexion au serveur SMTP localhost:2525...")
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.connect(('localhost', 2525))
        
        # Lire le message de bienvenue
        welcome = sock.recv(1024).decode('utf-8')
        print(f"<<< {welcome.strip()}")
        print()
        
        # Choisir l'expéditeur
        print("\n" + "=" * 70)
        print("📤 EXPÉDITEUR")
        print("=" * 70)
        
        sender_choice = input("\n1. Choisir un utilisateur de l'équipe\n2. Saisir une autre adresse\n\nVotre choix : ").strip()
        
        if sender_choice == "1":
            sender_name = get_user_choice("Qui envoie cet email ?", users)
            sender = f"{sender_name}@{domain}"
        else:
            sender = input("Adresse de l'expéditeur : ").strip()
        
        # Envoyer MAIL FROM
        send_command(sock, f"MAIL FROM:<{sender}>")
        
        # Choisir le(s) destinataire(s)
        print("\n" + "=" * 70)
        print("📥 DESTINATAIRE(S)")
        print("=" * 70)
        
        recipients = []
        while True:
            recipient_choice = input("\n1. Choisir un utilisateur de l'équipe\n2. Saisir une autre adresse\n3. Terminer et continuer\n\nVotre choix : ").strip()
            
            if recipient_choice == "3":
                if recipients:
                    break
                else:
                    print("❌ Vous devez ajouter au moins un destinataire !")
                    continue
            elif recipient_choice == "1":
                recipient_name = get_user_choice("Destinataire :", users)
                recipient = f"{recipient_name}@{domain}"
            else:
                recipient = input("Adresse du destinataire : ").strip()
            
            recipients.append(recipient)
            send_command(sock, f"RCPT TO:<{recipient}>")
            print(f"✅ Destinataire ajouté : {recipient}")
        
        # Préparer le contenu de l'email
        print("\n" + "=" * 70)
        print("✏️  CONTENU DE L'EMAIL")
        print("=" * 70)
        
        # Sujet
        subject = input("\nSujet de l'email : ").strip()
        if not subject:
            subject = "Email de test"
        
        # Corps du message
        body = get_multiline_input("\nCorps du message :")
        if body is None:
            print("❌ Annulation de l'envoi.")
            send_command(sock, "QUIT")
            sock.close()
            return
        
        # Construire l'email complet
        email_content = f"""Subject: {subject}
From: {sender}
To: {', '.join(recipients)}
Date: {datetime.now().strftime('%a, %d %b %Y %H:%M:%S %z')}

{body}"""
        
        # Aperçu avant envoi
        print("\n" + "=" * 70)
        print("👀 APERÇU DE L'EMAIL")
        print("=" * 70)
        print(email_content)
        print("=" * 70)
        
        # Confirmation
        confirmation = input("\n📧 Envoyer cet email ? (O/n) : ").strip().lower()
        if confirmation in ['n', 'non', 'no']:
            print("❌ Envoi annulé.")
            send_command(sock, "QUIT")
            sock.close()
            return
        
        # Envoyer l'email
        print("\n📤 Envoi en cours...")
        send_command(sock, "DATA")
        
        # Envoyer le contenu ligne par ligne
        for line in email_content.split('\n'):
            sock.sendall(f"{line}\r\n".encode('utf-8'))
        
        # Terminer avec un point seul
        response = send_command(sock, ".")
        
        # Vérifier le succès
        if response.startswith("250"):
            print("\n✅ EMAIL ENVOYÉ AVEC SUCCÈS !")
            print(f"   Expéditeur : {sender}")
            print(f"   Destinataire(s) : {', '.join(recipients)}")
            print(f"   Sujet : {subject}")
        else:
            print("\n❌ Erreur lors de l'envoi.")
        
        # Fermer la connexion
        print("\n🔌 Fermeture de la connexion...")
        send_command(sock, "QUIT")
        sock.close()
        
        print("\n" + "=" * 70)
        print("Test terminé ! Consultez le dossier 'mailboxes/' pour voir l'email.")
        print("=" * 70)
        
    except ConnectionRefusedError:
        print("\n❌ ERREUR: Impossible de se connecter au serveur SMTP")
        print("   Assurez-vous que le serveur est démarré :")
        print("   python src/main.py")
    except KeyboardInterrupt:
        print("\n\n❌ Test interrompu par l'utilisateur.")
    except Exception as e:
        print(f"\n❌ ERREUR: {e}")


def quick_test():
    """
    Test rapide avec les utilisateurs de l'équipe
    """
    print_header()
    print("⚡ MODE RAPIDE - Envoi d'un email de test entre membres de l'équipe\n")
    
    users = ["papou", "yves", "aminata", "salia", "abdel"]
    domain = "stri.fr"
    
    try:
        # Connexion
        print("🔌 Connexion au serveur SMTP localhost:2525...")
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.connect(('localhost', 2525))
        sock.recv(1024)  # Lire le welcome
        
        # Email de test entre membres de l'équipe
        sender = f"papou@{domain}"
        recipients = [f"yves@{domain}", f"aminata@{domain}", f"salia@{domain}", f"abdel@{domain}"]
        subject = "Réunion projet SMTP"
        body = """Bonjour à tous,

J'ai terminé de configurer le serveur SMTP/POP3 avec notre domaine stri.fr.

Pouvez-vous tester la réception de cet email ?

Cordialement,
Papou"""
        
        print(f"\n📧 Envoi d'un email de {sender}")
        print(f"   Destinataires : {', '.join(recipients)}")
        print(f"   Sujet : {subject}")
        
        # Envoyer
        send_command(sock, f"MAIL FROM:<{sender}>", False)
        sock.recv(1024)
        
        for recipient in recipients:
            send_command(sock, f"RCPT TO:<{recipient}>", False)
            sock.recv(1024)
        
        send_command(sock, "DATA", False)
        sock.recv(1024)
        
        email_content = f"""Subject: {subject}
From: {sender}
To: {', '.join(recipients)}
Date: {datetime.now().strftime('%a, %d %b %Y %H:%M:%S +0100')}

{body}"""
        
        for line in email_content.split('\n'):
            sock.sendall(f"{line}\r\n".encode('utf-8'))
        
        send_command(sock, ".")
        send_command(sock, "QUIT", False)
        sock.close()
        
        print("\n✅ Email de test envoyé avec succès !")
        
    except Exception as e:
        print(f"❌ ERREUR: {e}")


if __name__ == "__main__":
    print("\n🧪 TEST SMTP AVEC DOMAINE STRI.FR\n")
    print("Choisissez un mode :")
    print("  1. Mode interactif (saisir votre propre message)")
    print("  2. Mode rapide (email de test automatique)")
    print("  3. Quitter")
    
    choice = input("\nVotre choix : ").strip()
    
    if choice == "1":
        test_smtp_interactive()
    elif choice == "2":
        quick_test()
    else:
        print("Au revoir !")
