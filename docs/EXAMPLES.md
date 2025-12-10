# Exemples d'Utilisation - MailBox Server

## 1. Test avec Telnet - SMTP

### Envoi d'un email simple

```bash
# Ouvrir une connexion
telnet localhost 2525

# Le serveur répond :
# 220 MailBox Server SMTP Service Ready

# Envoyer les commandes :
MAIL FROM:<alice@example.com>
# 250 Ok: sender <alice@example.com> accepted

RCPT TO:<bob@example.com>
# 250 Ok: recipient <bob@example.com> accepted

DATA
# 354 End data with <CR><LF>.<CR><LF>

Subject: Réunion demain
From: alice@example.com
To: bob@example.com

Bonjour Bob,

N'oublie pas notre réunion demain à 10h.

Cordialement,
Alice
.
# 250 Ok: message accepted for delivery

QUIT
# 221 MailBox Server closing connection
```

### Envoi à plusieurs destinataires

```
MAIL FROM:<newsletter@company.com>
RCPT TO:<user1@example.com>
RCPT TO:<user2@example.com>
RCPT TO:<user3@example.com>
DATA
Subject: Newsletter Décembre

Chers abonnés,
Voici les nouvelles de ce mois...
.
QUIT
```

## 2. Test avec Telnet - POP3

### Consultation d'une boîte mail

```bash
# Ouvrir une connexion
telnet localhost 1110

# Le serveur répond :
# +OK MailBox Server POP3 Server Ready

# Authentification
USER bob@example.com
# +OK user bob@example.com accepted

PASS password
# +OK mailbox locked and ready, 2 messages (5234 octets)

# Obtenir le nombre de messages
STAT
# +OK 2 5234

# Lister les messages
LIST
# +OK 2 messages (5234 octets)
# 1 2617
# 2 2617
# .

# Lire le premier message
RETR 1
# +OK 2617 octets
# From: alice@example.com
# To: bob@example.com
# Subject: Réunion demain
# ...
# .

# Marquer pour suppression
DELE 1
# +OK message 1 deleted

# Annuler la suppression
RSET
# +OK

# Quitter
QUIT
# +OK MailBox Server POP3 server signing off
```

## 3. Configuration Thunderbird

### Ajouter un compte SMTP/POP3

1. **Ouvrir Thunderbird** → Menu → Nouveau compte → Compte de courrier existant

2. **Informations du compte** :
   - Nom : Bob Test
   - Adresse : bob@example.com
   - Mot de passe : password

3. **Configuration manuelle** :

   **Serveur entrant (POP3)** :
   ```
   Protocole : POP3
   Nom d'hôte : localhost
   Port : 1110
   SSL : Aucun
   Authentification : Mot de passe normal
   Nom d'utilisateur : bob@example.com
   ```

   **Serveur sortant (SMTP)** :
   ```
   Nom d'hôte : localhost
   Port : 2525
   SSL : Aucun
   Authentification : Aucune
   ```

4. **Terminé !** Vous pouvez maintenant :
   - Envoyer des emails via l'interface
   - Recevoir des emails en cliquant sur "Relever"

## 4. Scripts Python de Test

### Test SMTP automatisé

```bash
# Terminal 1 : Démarrer le serveur
python src/main.py

# Terminal 2 : Exécuter les tests
python tests/test_smtp.py
```

Résultat attendu :
```
==========================================================
TEST SMTP - Version 1 (Commandes basiques)
==========================================================

Connexion au serveur SMTP localhost:2525...
<<< 220 MailBox Server SMTP Service Ready

--- Test 1: Envoi d'un email simple ---
>>> MAIL FROM:<sender@example.com>
<<< 250 Ok: sender <sender@example.com> accepted
...
✅ Test SMTP terminé avec succès!
```

### Test POP3 automatisé

```bash
python tests/test_pop3.py
```

## 5. Vérification des Emails Stockés

### Explorer les boîtes mail créées

```bash
# Sous Windows PowerShell
cd "c:\Paul Sab\Projet SMTP\mailboxes"
dir

# Vous verrez :
# bob@example.com/
# alice@example.com/
# ...
```

### Lire un email directement

```bash
# Ouvrir un fichier .eml
cd "bob@example.com"
type email_20251210_143000_123456.eml
```

Contenu :
```
From: alice@example.com
To: bob@example.com
Date: Tue, 10 Dec 2025 14:30:00 +0100
Subject: Réunion demain

Bonjour Bob,

N'oublie pas notre réunion demain à 10h.

Cordialement,
Alice
```

### Consulter l'index JSON

```bash
type index.json
```

```json
{
  "mailbox": "bob@example.com",
  "total_emails": 2,
  "emails": [
    {
      "filename": "email_20251210_143000_123456.eml",
      "sender": "alice@example.com",
      "subject": "Réunion demain",
      "date": "2025-12-10T14:30:00+01:00",
      "size": 256
    }
  ]
}
```

## 6. Scénario Complet

### Scénario : Alice envoie un email à Bob, Bob le lit

**Étape 1** : Alice envoie un email
```bash
telnet localhost 2525
MAIL FROM:<alice@company.com>
RCPT TO:<bob@company.com>
DATA
Subject: Projet urgent

Bob, peux-tu regarder le dossier X ?
Merci, Alice
.
QUIT
```

**Étape 2** : Vérifier que l'email est stocké
```bash
dir "mailboxes\bob@company.com"
# email_20251210_150000_000000.eml existe
```

**Étape 3** : Bob consulte ses emails
```bash
telnet localhost 1110
USER bob@company.com
PASS password
STAT
# +OK 1 123
LIST
# 1 123
RETR 1
# ... contenu de l'email ...
QUIT
```

## 7. Tests de Robustesse

### Test des erreurs SMTP

```
telnet localhost 2525

# Essayer DATA sans MAIL FROM
DATA
# 503 Error: need MAIL command

# Essayer RCPT sans MAIL FROM
RCPT TO:<test@test.com>
# 503 Error: need MAIL command

# Commande invalide
BLABLA
# 502 Error: command not implemented
```

### Test des erreurs POP3

```
telnet localhost 1110

# Essayer STAT sans authentification
STAT
# -ERR command not available in this state

# RETR d'un message inexistant
USER bob@test.com
PASS password
RETR 9999
# -ERR no such message
```

## 8. Nettoyage

### Supprimer toutes les boîtes mail

```bash
# Windows PowerShell
cd "c:\Paul Sab\Projet SMTP"
Remove-Item -Recurse -Force mailboxes\*
```

### Redémarrer proprement

```bash
# Dans le terminal du serveur :
Ctrl+C

# Le serveur affiche :
# 🛑 Arrêt des serveurs en cours...
# ✅ Serveurs arrêtés proprement. Au revoir!
```

## Prochaines Étapes

Pour aller plus loin (Version 2+) :
1. Implémenter HELO/EHLO
2. Tester avec Thunderbird
3. Ajouter l'authentification SMTP
4. Implémenter IMAP (optionnel)
