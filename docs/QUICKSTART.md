# Guide de Démarrage Rapide - MailBox Server

## 🚀 Lancement Rapide

### 1. Démarrer le serveur
```bash
cd "c:\Paul Sab\Projet SMTP"
python src/main.py
```

Vous devriez voir :
```
    ╔═══════════════════════════════════════════╗
    ║        📧 MailBox Server v1.0            ║
    ║   Serveur SMTP/POP3 - Projet IUT         ║
    ╚═══════════════════════════════════════════╝
    
    Configuration:
    - SMTP: 127.0.0.1:2525
    - POP3: 127.0.0.1:1110
    
✅ Serveurs démarrés avec succès!
```

### 2. Tester avec les scripts automatisés

**Terminal 1** - Laisser le serveur tourner

**Terminal 2** - Exécuter les tests :
```bash
# Test SMTP
python tests/test_smtp.py

# Test POP3
python tests/test_pop3.py
```

### 3. Tester avec Telnet

#### Test SMTP
```bash
telnet localhost 2525
```

Puis tapez :
```
MAIL FROM:<sender@test.com>
RCPT TO:<recipient@test.com>
DATA
Subject: Mon Premier Email

Ceci est un test !
.
QUIT
```

#### Test POP3
```bash
telnet localhost 1110
```

Puis tapez :
```
USER recipient@test.com
PASS password
STAT
LIST
RETR 1
QUIT
```

## 📁 Structure des Fichiers

Après l'envoi d'emails, vous verrez :
```
mailboxes/
└── recipient@test.com/
    ├── email_20251210_143000_123456.eml
    ├── email_20251210_143015_234567.eml
    └── index.json
```

## 🎯 Prochaines Étapes (Version 2)

Pour passer à la Version 2, vous devrez ajouter :
- Commande `HELO` dans SMTP
- Commande `EHLO` (qui retourne 502)
- Compatibilité avec Thunderbird

## 📚 Ressources

- RFC 5321 (SMTP) : https://datatracker.ietf.org/doc/html/rfc5321
- RFC 1939 (POP3) : https://datatracker.ietf.org/doc/html/rfc1939
- Documentation complète : voir README.md

## ❓ Dépannage

**Le serveur ne démarre pas ?**
- Vérifiez que les ports 2525 et 1110 sont libres
- Sous Windows : `netstat -ano | findstr :2525`

**Erreur "Module not found" ?**
- Assurez-vous d'être dans le bon répertoire
- Vérifiez que Python 3.10+ est installé

**Les emails ne sont pas sauvegardés ?**
- Vérifiez que le dossier `mailboxes/` existe
- Regardez les logs du serveur pour les erreurs

## 📞 Support

En cas de problème, consultez :
1. Les logs du serveur (affichés dans la console)
2. Le fichier `logs/server.log` (si activé)
3. La documentation complète dans `README.md`
