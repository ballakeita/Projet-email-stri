# À Faire - Versions Futures

## Version 2 : HELO/EHLO

### Objectifs
- [ ] Implémenter la commande HELO
- [ ] Implémenter EHLO (retourner 502 "Command not implemented")
- [ ] Rendre le serveur compatible avec Thunderbird
- [ ] Tester l'envoi d'emails depuis Thunderbird

### Modifications à faire dans `smtp_server.py`

```python
def handle_helo(self, args):
    """Traite la commande HELO"""
    if not args:
        self.send_response(501, "Syntax: HELO hostname")
        return True
    
    self.client_hostname = args.strip()
    self.send_response(250, f"{config.SERVER_NAME} Hello {self.client_hostname}")
    return True

def handle_ehlo(self, args):
    """Traite la commande EHLO"""
    # Retourner 502 comme demandé dans le sujet
    self.send_response(502, "Command not implemented")
    return True
```

### Tests à effectuer
1. Telnet : Tester HELO et EHLO
2. Thunderbird : Configurer un compte et envoyer un email
3. Vidéo : Enregistrer une démo de l'utilisation avec Thunderbird

---

## Version 3 : POP3 (Déjà implémenté ✅)

Le serveur POP3 est déjà fonctionnel avec les commandes :
- USER / PASS
- STAT
- LIST
- RETR
- QUIT

---

## Version 4 : Fonctionnalités Avancées

### Options possibles

#### Option 1 : Authentification SMTP (AUTH PLAIN)

**Complexité** : Moyenne

**Modifications** :
- Ajouter la commande AUTH dans SMTP
- Stocker les mots de passe des utilisateurs
- Vérifier les identifiants avant MAIL FROM

**Code à ajouter** :
```python
def handle_auth(self, args):
    """Traite la commande AUTH PLAIN"""
    if not args.upper().startswith('PLAIN'):
        self.send_response(504, "Authentication mechanism not supported")
        return True
    
    # Implémenter l'authentification PLAIN
    # Format : base64(username\0username\0password)
    ...
```

#### Option 2 : DELE complète pour POP3

**Complexité** : Facile

**Modifications** :
- Implémenter vraiment la suppression des fichiers
- Gérer l'état UPDATE après QUIT
- Mettre à jour l'index.json

**Déjà commencé** : La base est en place dans `pop3_server.py`

#### Option 3 : Dashboard Web de Monitoring

**Complexité** : Élevée

**Besoins** :
- Serveur HTTP (Flask ou http.server)
- Interface HTML/CSS/JS
- Afficher : connexions actives, emails stockés, statistiques

**Fichiers à créer** :
```
src/web/
├── dashboard.py
├── templates/
│   └── index.html
└── static/
    ├── style.css
    └── script.js
```

#### Option 4 : Support Multi-Domaines

**Complexité** : Moyenne

**Modifications** :
- Accepter plusieurs domaines (exemple.com, test.fr)
- Vérifier que les adresses correspondent aux domaines acceptés
- Structure : `mailboxes/domaine/utilisateur/`

#### Option 5 : Commandes SMTP étendues

**Complexité** : Variable

Commandes à ajouter :
- `VRFY` : Vérifier qu'une adresse existe
- `EXPN` : Expansion d'une liste de diffusion
- `HELP` : Afficher l'aide des commandes
- `RSET` : Reset (déjà implémenté ✅)

#### Option 6 : Support IMAP (au lieu de POP3)

**Complexité** : Très élevée

**Différences avec POP3** :
- Gestion des dossiers (Inbox, Sent, Trash...)
- États des messages (lu/non lu, flags)
- Synchronisation bidirectionnelle
- Recherche avancée

**Non recommandé** pour un projet étudiant de courte durée.

---

## Diagrammes UML Manquants

### À créer pour le rapport

1. **Diagramme de Classes Complet**
   - Toutes les classes avec attributs et méthodes
   - Relations : héritage, composition, dépendances
   - Outil : PlantUML, Draw.io, ou StarUML

2. **Diagramme de Séquence SMTP**
   - Interaction complète : Client → SMTP → Storage
   - Inclure les cas d'erreur

3. **Diagramme de Séquence POP3**
   - Authentification + consultation
   - Suppression de messages

4. **Diagramme de Composants**
   - Vue d'ensemble du système
   - Dépendances entre modules

5. **Diagramme d'États**
   - États d'une session POP3 (AUTHORIZATION → TRANSACTION → UPDATE)
   - États d'une session SMTP

6. **Diagramme de Déploiement**
   - Architecture physique
   - Client ↔ Réseau ↔ Serveur ↔ Stockage

---

## Documentation Vidéo

### Idées pour la vidéo de démonstration

**Durée recommandée** : 3-5 minutes

**Structure proposée** :

1. **Introduction** (30s)
   - Présentation du projet
   - Équipe et objectifs

2. **Démarrage** (30s)
   - Montrer le lancement du serveur
   - Afficher les logs

3. **Test SMTP avec Telnet** (1min)
   - Envoi d'un email complet
   - Vérification du fichier créé

4. **Test POP3 avec Telnet** (1min)
   - Authentification
   - Liste et récupération d'un message

5. **Test avec Thunderbird** (1-2min)
   - Configuration du compte
   - Envoi et réception d'un email

6. **Conclusion** (30s)
   - Récapitulatif des fonctionnalités
   - Perspectives (Version 2+)

**Outils de capture** :
- OBS Studio (gratuit)
- ShareX (Windows)
- Loom (navigateur)

---

## Checklist Avant Livraison

### Code
- [ ] Tous les fichiers sont commentés
- [ ] Le code suit les conventions Python (PEP 8)
- [ ] Pas de code mort ou commenté
- [ ] Les imports sont organisés
- [ ] Les tests passent sans erreur

### Documentation
- [ ] README.md complet
- [ ] Architecture documentée
- [ ] Exemples d'utilisation
- [ ] Guide de démarrage rapide
- [ ] Diagrammes UML exportés en PDF

### Tests
- [ ] Tests SMTP fonctionnent
- [ ] Tests POP3 fonctionnent
- [ ] Test avec Thunderbird réussi
- [ ] Cas d'erreur gérés

### Rapport
- [ ] Introduction rédigée
- [ ] Choix techniques justifiés
- [ ] Diagrammes UML intégrés
- [ ] Difficultés rencontrées mentionnées
- [ ] Manuel utilisateur inclus

### Vidéo
- [ ] Vidéo enregistrée
- [ ] Audio clair
- [ ] Durée appropriée (3-5min)
- [ ] Uploadée sur YouTube
- [ ] Lien testé

### Livrable Final
- [ ] Code source (zip ou repo Git)
- [ ] Rapport PDF
- [ ] Lien vidéo
- [ ] Déposé sur stri.fr avant la deadline

---

## Ressources Utiles

### Documentation Officielle
- RFC 5321 (SMTP) : https://datatracker.ietf.org/doc/html/rfc5321
- RFC 1939 (POP3) : https://datatracker.ietf.org/doc/html/rfc1939
- RFC 5322 (Format email) : https://datatracker.ietf.org/doc/html/rfc5322

### Outils
- Telnet (Windows) : `dism /online /Enable-Feature /FeatureName:TelnetClient`
- Thunderbird : https://www.thunderbird.net/
- PlantUML : https://plantuml.com/

### Tutoriels
- Python sockets : https://docs.python.org/3/howto/sockets.html
- Threading Python : https://docs.python.org/3/library/threading.html

---

**Date de création** : 10 décembre 2025  
**Dernière mise à jour** : 10 décembre 2025
