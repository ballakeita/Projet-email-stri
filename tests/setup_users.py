"""
Script de création des utilisateurs de l'équipe
Crée les boîtes mail et quelques emails de démonstration
"""

import sys
from pathlib import Path

# Ajouter le répertoire parent au path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from core.email import Email
from core.mailbox import Mailbox
from core.storage import Storage
import config
from datetime import datetime, timedelta


def create_team_mailboxes():
    """
    Crée les boîtes mail pour toute l'équipe
    """
    print("=" * 70)
    print("👥 CRÉATION DES UTILISATEURS - ÉQUIPE STRI.FR")
    print("=" * 70)
    print()
    
    # Initialiser le stockage
    config.ensure_directories()
    storage = Storage(config.MAILBOXES_DIR)
    
    users = config.TEAM_USERS
    domain = config.DEFAULT_DOMAIN
    
    print(f"📧 Création des boîtes mail pour {len(users)} utilisateurs...")
    print()
    
    # Créer les boîtes mail
    for user in users:
        email_address = f"{user}@{domain}"
        mailbox = Mailbox(email_address, storage)
        
        # Vérifier si la boîte existe déjà
        if mailbox.exists():
            print(f"✅ {email_address:30} (existe déjà)")
        else:
            # Créer un email de bienvenue
            welcome_email = Email(
                sender=f"admin@{domain}",
                recipient=email_address,
                data=f"""Subject: Bienvenue sur MailBox Server !
From: admin@{domain}
To: {email_address}
Date: {datetime.now().strftime('%a, %d %b %Y %H:%M:%S +0100')}

Bonjour {user.capitalize()},

Bienvenue sur le serveur de messagerie MailBox !

Votre boîte mail a été créée avec succès.
Vous pouvez maintenant :
- Envoyer des emails avec SMTP (port 2525)
- Consulter vos emails avec POP3 (port 1110)

Identifiants :
- Adresse : {email_address}
- Mot de passe : password

Pour tester :
  python tests/test_smtp_interactive.py
  python tests/test_pop3_interactive.py

Cordialement,
L'équipe MailBox Server"""
            )
            
            mailbox.add_email(welcome_email)
            print(f"✅ {email_address:30} (créée avec email de bienvenue)")
    
    print()
    print("=" * 70)
    print("✅ Toutes les boîtes mail ont été créées avec succès !")
    print("=" * 70)


def create_demo_emails():
    """
    Crée quelques emails de démonstration entre les membres de l'équipe
    """
    print()
    print("=" * 70)
    print("📧 CRÉATION D'EMAILS DE DÉMONSTRATION")
    print("=" * 70)
    print()
    
    storage = Storage(config.MAILBOXES_DIR)
    domain = config.DEFAULT_DOMAIN
    
    # Email 1 : Papou -> Yves
    email1 = Email(
        sender=f"papou@{domain}",
        recipient=f"yves@{domain}",
        data=f"""Subject: Question sur le projet SMTP
From: papou@{domain}
To: yves@{domain}
Date: {(datetime.now() - timedelta(hours=2)).strftime('%a, %d %b %Y %H:%M:%S +0100')}

Salut Yves,

J'ai une question concernant l'implémentation du protocole SMTP.
Comment gères-tu la commande DATA avec plusieurs destinataires ?

Merci,
Papou"""
    )
    
    mailbox = Mailbox(f"yves@{domain}", storage)
    mailbox.add_email(email1)
    print("✅ Email créé : papou → yves (Question projet)")
    
    # Email 2 : Aminata -> Tous
    for recipient in ["papou", "yves", "salia", "abdel"]:
        email2 = Email(
            sender=f"aminata@{domain}",
            recipient=f"{recipient}@{domain}",
            data=f"""Subject: Réunion demain 10h
From: aminata@{domain}
To: papou@{domain}, yves@{domain}, salia@{domain}, abdel@{domain}
Date: {(datetime.now() - timedelta(hours=1)).strftime('%a, %d %b %Y %H:%M:%S +0100')}

Bonjour à tous,

Je vous rappelle la réunion de demain à 10h pour faire le point sur le projet.

Ordre du jour :
1. Avancement de chacun
2. Tests avec Thunderbird
3. Préparation de la vidéo de démo

À demain !
Aminata"""
        )
        
        mailbox = Mailbox(f"{recipient}@{domain}", storage)
        mailbox.add_email(email2)
    
    print("✅ Email créé : aminata → tous (Réunion)")
    
    # Email 3 : Salia -> Papou
    email3 = Email(
        sender=f"salia@{domain}",
        recipient=f"papou@{domain}",
        data=f"""Subject: Re: Question sur le projet SMTP
From: salia@{domain}
To: papou@{domain}
Date: {(datetime.now() - timedelta(minutes=30)).strftime('%a, %d %b %Y %H:%M:%S +0100')}

Salut Papou,

J'ai vu ta question à Yves. Je peux t'aider si tu veux.
Pour les multiples destinataires, il faut bien gérer la liste dans rcpt_to[].

Dis-moi si tu as besoin d'aide.

Salia"""
    )
    
    mailbox = Mailbox(f"papou@{domain}", storage)
    mailbox.add_email(email3)
    print("✅ Email créé : salia → papou (Réponse)")
    
    # Email 4 : Abdel -> Tous
    email4 = Email(
        sender=f"abdel@{domain}",
        recipient=f"papou@{domain}",
        data=f"""Subject: Tests POP3 réussis !
From: abdel@{domain}
To: papou@{domain}
Date: {datetime.now().strftime('%a, %d %b %Y %H:%M:%S +0100')}

Hey Papou,

J'ai testé le serveur POP3 et tout fonctionne parfaitement !

Les commandes LIST, RETR, STAT marchent nickel.
Bravo pour le travail !

Abdel"""
    )
    
    mailbox = Mailbox(f"papou@{domain}", storage)
    mailbox.add_email(email4)
    print("✅ Email créé : abdel → papou (Tests réussis)")
    
    print()
    print("=" * 70)
    print("✅ Emails de démonstration créés avec succès !")
    print("=" * 70)


def show_summary():
    """
    Affiche un résumé des boîtes mail créées
    """
    print()
    print("=" * 70)
    print("📊 RÉSUMÉ DES BOÎTES MAIL")
    print("=" * 70)
    print()
    
    storage = Storage(config.MAILBOXES_DIR)
    domain = config.DEFAULT_DOMAIN
    
    print(f"{'Utilisateur':<20} {'Adresse':<30} {'Emails':<10}")
    print("-" * 70)
    
    for user in config.TEAM_USERS:
        email_address = f"{user}@{domain}"
        mailbox = Mailbox(email_address, storage)
        count = mailbox.get_count()
        print(f"{user.capitalize():<20} {email_address:<30} {count} email(s)")
    
    print("-" * 70)
    print()
    print("💡 Pour consulter vos emails :")
    print("   python tests/test_pop3_interactive.py")
    print()
    print("💡 Pour envoyer un email :")
    print("   python tests/test_smtp_interactive.py")
    print()


if __name__ == "__main__":
    print("\n🚀 INITIALISATION DU SERVEUR MAILBOX\n")
    
    try:
        # Créer les boîtes mail
        create_team_mailboxes()
        
        # Demander si on veut créer des emails de démo
        print()
        choice = input("Voulez-vous créer des emails de démonstration ? (O/n) : ").strip().lower()
        
        if choice in ['o', 'oui', 'yes', '']:
            create_demo_emails()
        
        # Afficher le résumé
        show_summary()
        
    except Exception as e:
        print(f"\n❌ ERREUR : {e}")
        import traceback
        traceback.print_exc()
