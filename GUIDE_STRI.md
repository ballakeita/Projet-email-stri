# Guide de Démarrage Rapide - Version stri.fr

## 🚀 Personnalisation pour votre équipe

Ce serveur est maintenant configuré pour l'équipe avec :
- **Domaine** : stri.fr
- **Utilisateurs** : papou, yves, aminata, salia, abdel

## 📧 Configuration

Chaque membre a une adresse email :
- papou@stri.fr
- yves@stri.fr
- aminata@stri.fr
- salia@stri.fr
- abdel@stri.fr

**Mot de passe par défaut** : `password`

## 🎯 Étape 1 : Initialiser les boîtes mail

```bash
python tests/setup_users.py
```

Ce script va :
- ✅ Créer les 5 boîtes mail
- ✅ Envoyer un email de bienvenue à chacun
- ✅ Créer quelques emails de démonstration

## 🎯 Étape 2 : Démarrer le serveur

```bash
python src/main.py
```

## 🎯 Étape 3 : Envoyer votre propre email (INTERACTIF)

```bash
python tests/test_smtp_interactive.py
```

**Mode interactif** - Vous pourrez :
1. Choisir l'expéditeur (vous ou un autre membre)
2. Choisir le(s) destinataire(s)
3. **ÉCRIRE VOTRE PROPRE MESSAGE** ✏️
4. Voir un aperçu avant envoi
5. Confirmer l'envoi

### Exemple d'utilisation :

```
🧪 TEST SMTP AVEC DOMAINE STRI.FR

Choisissez un mode :
  1. Mode interactif (saisir votre propre message)
  2. Mode rapide (email de test automatique)

Votre choix : 1

📤 EXPÉDITEUR
1. Choisir un utilisateur de l'équipe
2. Saisir une autre adresse

Votre choix : 1

Qui envoie cet email ?
  1. papou
  2. yves
  3. aminata
  4. salia
  5. abdel

Votre choix : 1

📥 DESTINATAIRE(S)
1. Choisir un utilisateur de l'équipe
2. Saisir une autre adresse
3. Terminer et continuer

Votre choix : 1

Destinataire :
  1. papou
  2. yves
  3. aminata
  4. salia
  5. abdel

Votre choix : 2

✅ Destinataire ajouté : yves@stri.fr

Votre choix : 3

✏️  CONTENU DE L'EMAIL

Sujet de l'email : Avancement du projet

Corps du message :
(Tapez une ligne vide pour terminer)
--------------------------------------------------
Salut Yves,

J'ai terminé l'implémentation du serveur SMTP.
Peux-tu tester de ton côté ?

Merci !

👀 APERÇU DE L'EMAIL
======================================================================
Subject: Avancement du projet
From: papou@stri.fr
To: yves@stri.fr
Date: Tue, 10 Dec 2025 14:30:00 +0100

Salut Yves,

J'ai terminé l'implémentation du serveur SMTP.
Peux-tu tester de ton côté ?

Merci !
======================================================================

📧 Envoyer cet email ? (O/n) : o

✅ EMAIL ENVOYÉ AVEC SUCCÈS !
```

## 🎯 Étape 4 : Consulter vos emails (INTERACTIF)

```bash
python tests/test_pop3_interactive.py
```

**Mode interactif** - Vous pourrez :
1. Vous connecter avec votre compte
2. Voir les statistiques de votre boîte
3. Lister tous vos messages
4. **LIRE VOS MESSAGES** 📖
5. Supprimer des messages si besoin

### Exemple d'utilisation :

```
🧪 TEST POP3 AVEC DOMAINE STRI.FR

Choisissez un mode :
  1. Mode interactif (consultation détaillée)
  2. Mode rapide (affichage rapide des emails)

Votre choix : 1

🔐 AUTHENTIFICATION
1. Choisir un utilisateur de l'équipe
2. Saisir une autre adresse

Votre choix : 1

Quel utilisateur ?
  1. papou
  2. yves
  3. aminata
  4. salia
  5. abdel

Votre choix : 2

Mot de passe : password

✅ Authentification réussie !

📬 BOÎTE MAIL - yves@stri.fr

Que voulez-vous faire ?
  1. Voir les statistiques (STAT)
  2. Lister les messages (LIST)
  3. Lire un message (RETR)
  4. Marquer un message pour suppression (DELE)
  5. Annuler les suppressions (RSET)
  6. Quitter

Votre choix : 3

📧 Numéro du message à lire : 1

📖 Lecture du message 1...
======================================================================
Subject: Avancement du projet
From: papou@stri.fr
To: yves@stri.fr
Date: Tue, 10 Dec 2025 14:30:00 +0100

Salut Yves,

J'ai terminé l'implémentation du serveur SMTP.
Peux-tu tester de ton côté ?

Merci !
======================================================================
```

## 🎯 Tests Rapides (Non-interactifs)

Si vous voulez juste tester rapidement sans saisir de texte :

### Test SMTP rapide
```bash
python tests/test_smtp.py
```

### Test POP3 rapide
```bash
python tests/test_pop3.py
```

## 📁 Vérifier les emails stockés

Les emails sont dans :
```
mailboxes/
├── papou@stri.fr/
│   ├── email_*.eml
│   └── index.json
├── yves@stri.fr/
├── aminata@stri.fr/
├── salia@stri.fr/
└── abdel@stri.fr/
```

## 🔧 Test avec Telnet

### Envoyer un email
```bash
telnet localhost 2525

MAIL FROM:<papou@stri.fr>
RCPT TO:<yves@stri.fr>
DATA
Subject: Test manuel

Ceci est un test manuel via Telnet !
.
QUIT
```

### Lire un email
```bash
telnet localhost 1110

USER yves@stri.fr
PASS password
LIST
RETR 1
QUIT
```

## 📊 Résumé des Commandes

| Action | Commande |
|--------|----------|
| Démarrer le serveur | `python src/main.py` |
| Créer les utilisateurs | `python tests/setup_users.py` |
| **Envoyer VOTRE message** | `python tests/test_smtp_interactive.py` |
| **Lire VOS emails** | `python tests/test_pop3_interactive.py` |
| Test auto SMTP | `python tests/test_smtp.py` |
| Test auto POP3 | `python tests/test_pop3.py` |

## 💡 Conseils

1. **Toujours démarrer le serveur en premier** : `python src/main.py`
2. **Initialiser les users une seule fois** : `python tests/setup_users.py`
3. **Utilisez les scripts interactifs** pour écrire vos propres messages
4. **Les emails persistent** même après redémarrage du serveur

## ❓ Besoin d'aide ?

- Documentation complète : `README.md`
- Architecture : `docs/ARCHITECTURE.md`
- Exemples : `docs/EXAMPLES.md`

---

**Bonne chance avec votre projet ! 🚀**
