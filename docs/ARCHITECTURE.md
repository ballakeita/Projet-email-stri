# Architecture du Projet - MailBox Server

## Vue d'Ensemble

Le projet suit une architecture en 3 couches :

```
┌─────────────────────────────────────────┐
│     Couche Protocole (SMTP/POP3)       │
│  - smtp_server.py                      │
│  - pop3_server.py                      │
└─────────────────────────────────────────┘
                 ↓
┌─────────────────────────────────────────┐
│      Couche Métier (Domain)            │
│  - Email (représentation)              │
│  - Mailbox (opérations)                │
└─────────────────────────────────────────┘
                 ↓
┌─────────────────────────────────────────┐
│     Couche Persistance (Storage)       │
│  - Système de fichiers                 │
│  - Format .eml + index.json            │
└─────────────────────────────────────────┘
```

## Diagramme de Classes Simplifié

```
┌─────────────┐
│   Email     │
├─────────────┤
│ sender      │
│ recipient   │
│ data        │
│ date        │
│ subject     │
│ size        │
├─────────────┤
│ to_eml()    │
│ from_eml()  │
└─────────────┘
       ↓ utilisé par
┌─────────────┐
│  Mailbox    │
├─────────────┤
│ address     │
│ storage     │
├─────────────┤
│ add_email() │
│ get_emails()│
│ get_count() │
└─────────────┘
       ↓ utilise
┌─────────────┐
│  Storage    │
├─────────────┤
│ base_dir    │
├─────────────┤
│ save_email()│
│ get_emails()│
│ get_stats() │
└─────────────┘
```

## Flux SMTP (Envoi d'un Email)

```
Client                SMTPServer           Storage
  │                        │                  │
  ├──CONNECT──────────────>│                  │
  │<─────220 Welcome───────┤                  │
  │                        │                  │
  ├──MAIL FROM:───────────>│                  │
  │<─────250 OK────────────┤                  │
  │                        │                  │
  ├──RCPT TO:─────────────>│                  │
  │<─────250 OK────────────┤                  │
  │                        │                  │
  ├──DATA─────────────────>│                  │
  │<─────354 Start─────────┤                  │
  │                        │                  │
  ├──[contenu email]──────>│                  │
  ├──.────────────────────>│                  │
  │                        ├──save_email()──>│
  │                        │<─────OK──────────┤
  │<─────250 Accepted──────┤                  │
  │                        │                  │
  ├──QUIT─────────────────>│                  │
  │<─────221 Bye───────────┤                  │
  └────────────────────────┴──────────────────┘
```

## Flux POP3 (Consultation d'Emails)

```
Client                POP3Server           Storage
  │                        │                  │
  ├──CONNECT──────────────>│                  │
  │<─────+OK Welcome───────┤                  │
  │                        │                  │
  ├──USER address─────────>│                  │
  │<─────+OK───────────────┤                  │
  │                        │                  │
  ├──PASS password────────>│                  │
  │                        ├──get_emails()──>│
  │                        │<─────list────────┤
  │<─────+OK mailbox ready─┤                  │
  │                        │                  │
  ├──STAT─────────────────>│                  │
  │<─────+OK 3 12500───────┤                  │
  │                        │                  │
  ├──LIST─────────────────>│                  │
  │<─────+OK 3 messages────┤                  │
  │<─────1 4523────────────┤                  │
  │<─────2 3997────────────┤                  │
  │<─────3 4000────────────┤                  │
  │<─────.─────────────────┤                  │
  │                        │                  │
  ├──RETR 1───────────────>│                  │
  │                        ├──get_email(1)──>│
  │                        │<─────email───────┤
  │<─────+OK───────────────┤                  │
  │<─────[contenu email]───┤                  │
  │<─────.─────────────────┤                  │
  │                        │                  │
  ├──QUIT─────────────────>│                  │
  │<─────+OK Bye───────────┤                  │
  └────────────────────────┴──────────────────┘
```

## Gestion de la Concurrence

Les serveurs utilisent le **threading** pour gérer plusieurs clients simultanément :

```
┌──────────────────┐
│  Main Thread     │
│  - Lance SMTP    │
│  - Lance POP3    │
└──────────────────┘
         │
         ├─────────────────┐
         │                 │
┌────────▼───────┐  ┌──────▼────────┐
│  SMTP Thread   │  │  POP3 Thread  │
│  - Écoute 2525 │  │  - Écoute 1110│
└────────┬───────┘  └───────┬───────┘
         │                  │
    ┌────┴────┐        ┌────┴────┐
    │ Client1 │        │ Client3 │
    │ Thread  │        │ Thread  │
    └─────────┘        └─────────┘
    ┌─────────┐
    │ Client2 │
    │ Thread  │
    └─────────┘
```

## Format de Stockage

### Fichier .eml (RFC 5322)
```
From: sender@example.com
To: recipient@example.com
Date: Tue, 10 Dec 2025 14:30:00 +0100
Subject: Test Email

Ceci est le corps de l'email.
```

### Fichier index.json
```json
{
  "mailbox": "recipient@example.com",
  "total_emails": 2,
  "emails": [
    {
      "filename": "email_20251210_143000_123456.eml",
      "sender": "sender@example.com",
      "subject": "Test Email",
      "date": "2025-12-10T14:30:00+01:00",
      "size": 256
    }
  ]
}
```

## Patterns de Conception Utilisés

1. **Session Pattern** : Chaque connexion client = 1 session
2. **Strategy Pattern** : Command handlers (handle_mail, handle_rcpt, etc.)
3. **Repository Pattern** : Storage abstrait l'accès aux données
4. **Singleton** : Configuration globale

## Extensibilité (Version 4)

L'architecture permet d'ajouter facilement :
- Nouveaux protocoles (IMAP)
- Authentification (AUTH PLAIN, LOGIN)
- Base de données (remplacer Storage)
- Chiffrement (TLS/SSL)
- Filtres anti-spam
- Quotas utilisateurs

## Points d'Attention

1. **Thread Safety** : Chaque session a son propre Storage
2. **Gestion Mémoire** : Taille max des emails (10 MB)
3. **Validation** : Format des adresses email
4. **Robustesse** : Try/catch autour des opérations I/O
5. **Logs** : Tous les échanges sont tracés
