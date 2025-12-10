# MailBox Server - Serveur SMTP/POP3

## 📧 Description

**MailBox Server** est un serveur de messagerie électronique implémentant les protocoles SMTP et POP3 conformément aux RFC 5321 (SMTP) et RFC 1939 (POP3).

Ce projet est développé de manière incrémentale en 4 versions :
- **Version 1** : SMTP basique (MAIL, RCPT, DATA)
- **Version 2** : Gestion HELO/EHLO
- **Version 3** : Ajout du protocole POP3
- **Version 4** : Fonctionnalités avancées (authentification, etc.)

## 🏗️ Architecture

```
Projet SMTP/
├── src/                    # Code source principal
│   ├── core/              # Classes métier
│   │   ├── email.py       # Gestion des emails
│   │   ├── mailbox.py     # Gestion des boîtes mail
│   │   └── storage.py     # Persistance des données
│   ├── protocols/         # Implémentation des protocoles
│   │   ├── smtp_server.py # Serveur SMTP
│   │   └── pop3_server.py # Serveur POP3
│   ├── config.py          # Configuration
│   └── main.py            # Point d'entrée
├── mailboxes/             # Stockage des emails
├── docs/                  # Documentation et UML
├── tests/                 # Scripts de test
└── README.md
```

## 🚀 Installation

### Prérequis
- Python 3.10 ou supérieur
- Aucune dépendance externe (utilise uniquement la bibliothèque standard)

### Configuration
```bash
cd "c:\Paul Sab\Projet SMTP"
```

## 📖 Manuel d'Utilisation

### Démarrage du serveur

```bash
python src/main.py
```

Le serveur démarre avec :
- **SMTP** sur le port `2525`
- **POP3** sur le port `1110` (Version 3+)

### Test avec Telnet

#### Test SMTP
```bash
telnet localhost 2525
MAIL FROM:<sender@example.com>
RCPT TO:<recipient@example.com>
DATA
Subject: Test Email
From: sender@example.com
To: recipient@example.com

Ceci est un email de test.
.
QUIT
```

#### Test POP3 (Version 3+)
```bash
telnet localhost 1110
USER recipient@example.com
PASS password
STAT
LIST
RETR 1
QUIT
```

### Configuration avec Thunderbird

1. Créer un nouveau compte
2. Configuration manuelle :
   - **Serveur entrant (POP3)** :
     - Serveur : `localhost`
     - Port : `1110`
     - Sécurité : Aucune
   - **Serveur sortant (SMTP)** :
     - Serveur : `localhost`
     - Port : `2525`
     - Sécurité : Aucune

## 🎯 Fonctionnalités par Version

### Version 1 : SMTP Basique ✅
- Commandes implémentées :
  - `MAIL FROM:<address>` : Définir l'expéditeur
  - `RCPT TO:<address>` : Définir le destinataire
  - `DATA` : Envoyer le contenu de l'email
  - `QUIT` : Fermer la connexion
- Stockage : 1 fichier .eml par email dans `mailboxes/`

### Version 2 : HELO/EHLO ⏳
- `HELO <domain>` : Identification du client
- `EHLO <domain>` : Retourne 502 (non implémenté)
- Compatible avec les clients standards (Thunderbird)

### Version 3 : POP3 ⏳
- Commandes POP3 :
  - `USER <username>` : Identification
  - `PASS <password>` : Authentification
  - `STAT` : Statistiques de la boîte
  - `LIST [msg]` : Liste des messages
  - `RETR <msg>` : Récupérer un message
  - `QUIT` : Déconnexion

### Version 4 : Options Avancées ⏳
- Authentification SMTP (AUTH PLAIN)
- Commande DELE pour supprimer des emails
- Dashboard de monitoring
- Support multi-domaines

## 📊 Diagrammes UML

Les diagrammes sont disponibles dans le dossier `docs/` :
- Diagramme de classes
- Diagramme de séquence (SMTP et POP3)
- Diagramme de composants
- Diagramme d'états

## 🧪 Tests

Exécuter les tests automatisés :
```bash
python tests/test_smtp.py
python tests/test_pop3.py
```

## 📝 Format des Fichiers

### Structure d'un email (.eml)
```
From: sender@example.com
To: recipient@example.com
Date: Tue, 10 Dec 2025 14:30:00 +0100
Subject: Test Email

Ceci est le corps de l'email.
```

### Structure d'une boîte mail
```
mailboxes/
└── recipient@example.com/
    ├── email_001.eml
    ├── email_002.eml
    └── config.json
```

## 👥 Équipe de Développement

Trinôme : [Noms à compléter]

## 📚 Références

- [RFC 5321 - SMTP](https://datatracker.ietf.org/doc/html/rfc5321)
- [RFC 1939 - POP3](https://datatracker.ietf.org/doc/html/rfc1939)
- [RFC 3501 - IMAP](https://datatracker.ietf.org/doc/html/rfc3501)

## 📄 Licence

Projet académique - IUT/Université [À compléter]

---

**Date de dernière mise à jour** : 10 décembre 2025
