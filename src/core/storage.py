"""
Classe Storage - Gestion de la persistance des emails
Responsable du stockage et de la récupération des emails sur le disque
"""

import os
import json
from pathlib import Path
from datetime import datetime
from typing import List, Optional
from .email import Email


class Storage:
    """
    Gère le stockage des emails sur le système de fichiers
    """
    
    def __init__(self, base_dir: Path):
        """
        Initialise le système de stockage
        
        Args:
            base_dir (Path): Répertoire de base pour le stockage
        """
        self.base_dir = base_dir
        self.base_dir.mkdir(exist_ok=True)
    
    def save_email(self, email: Email) -> str:
        """
        Sauvegarde un email sur le disque
        
        Args:
            email (Email): L'email à sauvegarder
            
        Returns:
            str: Chemin du fichier créé
        """
        # Créer le répertoire de la boîte mail si nécessaire
        recipient = email.recipient.replace('<', '').replace('>', '').strip()
        mailbox_dir = self.base_dir / recipient
        mailbox_dir.mkdir(exist_ok=True)
        
        # Générer un nom de fichier unique basé sur le timestamp
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
        filename = f"email_{timestamp}.eml"
        filepath = mailbox_dir / filename
        
        # Sauvegarder l'email au format .eml
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(email.to_eml_format())
        
        # Mettre à jour le fichier d'index (métadonnées)
        self._update_index(mailbox_dir, email, filename)
        
        return str(filepath)
    
    def _update_index(self, mailbox_dir: Path, email: Email, filename: str):
        """
        Met à jour le fichier d'index JSON de la boîte mail
        
        Args:
            mailbox_dir (Path): Répertoire de la boîte mail
            email (Email): L'email ajouté
            filename (str): Nom du fichier email
        """
        index_file = mailbox_dir / "index.json"
        
        # Charger l'index existant ou créer un nouveau
        if index_file.exists():
            with open(index_file, 'r', encoding='utf-8') as f:
                index = json.load(f)
        else:
            index = {
                "mailbox": str(mailbox_dir.name),
                "total_emails": 0,
                "emails": []
            }
        
        # Ajouter l'entrée du nouvel email
        email_entry = {
            "filename": filename,
            "sender": email.sender,
            "subject": email.subject,
            "date": email.date.isoformat(),
            "size": email.size
        }
        
        index["emails"].append(email_entry)
        index["total_emails"] = len(index["emails"])
        
        # Sauvegarder l'index mis à jour
        with open(index_file, 'w', encoding='utf-8') as f:
            json.dump(index, f, indent=2, ensure_ascii=False)
    
    def get_emails(self, mailbox_name: str) -> List[Email]:
        """
        Récupère tous les emails d'une boîte mail
        
        Args:
            mailbox_name (str): Nom de la boîte mail (adresse email)
            
        Returns:
            List[Email]: Liste des emails
        """
        mailbox_name = mailbox_name.replace('<', '').replace('>', '').strip()
        mailbox_dir = self.base_dir / mailbox_name
        
        if not mailbox_dir.exists():
            return []
        
        emails = []
        # Lister tous les fichiers .eml
        for eml_file in sorted(mailbox_dir.glob("*.eml")):
            try:
                email = Email.from_eml_file(str(eml_file))
                emails.append(email)
            except Exception as e:
                print(f"Erreur lors du chargement de {eml_file}: {e}")
        
        return emails
    
    def get_email_by_index(self, mailbox_name: str, index: int) -> Optional[Email]:
        """
        Récupère un email spécifique par son index
        
        Args:
            mailbox_name (str): Nom de la boîte mail
            index (int): Index de l'email (1-based)
            
        Returns:
            Optional[Email]: L'email ou None si non trouvé
        """
        emails = self.get_emails(mailbox_name)
        if 1 <= index <= len(emails):
            return emails[index - 1]
        return None
    
    def get_mailbox_stats(self, mailbox_name: str) -> dict:
        """
        Récupère les statistiques d'une boîte mail
        
        Args:
            mailbox_name (str): Nom de la boîte mail
            
        Returns:
            dict: Statistiques (nombre d'emails, taille totale)
        """
        emails = self.get_emails(mailbox_name)
        total_size = sum(email.size for email in emails)
        
        return {
            "count": len(emails),
            "total_size": total_size
        }
    
    def mailbox_exists(self, mailbox_name: str) -> bool:
        """
        Vérifie si une boîte mail existe
        
        Args:
            mailbox_name (str): Nom de la boîte mail
            
        Returns:
            bool: True si elle existe
        """
        mailbox_name = mailbox_name.replace('<', '').replace('>', '').strip()
        return (self.base_dir / mailbox_name).exists()
    
    def delete_email(self, mailbox_name: str, index: int) -> bool:
        """
        Supprime un email (pour Version 4)
        
        Args:
            mailbox_name (str): Nom de la boîte mail
            index (int): Index de l'email à supprimer
            
        Returns:
            bool: True si supprimé avec succès
        """
        mailbox_name = mailbox_name.replace('<', '').replace('>', '').strip()
        mailbox_dir = self.base_dir / mailbox_name
        
        if not mailbox_dir.exists():
            return False
        
        eml_files = sorted(mailbox_dir.glob("*.eml"))
        if 1 <= index <= len(eml_files):
            eml_files[index - 1].unlink()
            return True
        
        return False


if __name__ == "__main__":
    # Test du système de stockage
    from pathlib import Path
    
    # Créer un stockage de test
    test_dir = Path("test_mailboxes")
    storage = Storage(test_dir)
    
    # Créer un email de test
    test_email = Email(
        sender="sender@test.com",
        recipient="recipient@test.com",
        data="Subject: Test\n\nCeci est un test."
    )
    
    # Sauvegarder l'email
    filepath = storage.save_email(test_email)
    print(f"Email sauvegardé: {filepath}")
    
    # Récupérer les statistiques
    stats = storage.get_mailbox_stats("recipient@test.com")
    print(f"Statistiques: {stats}")
    
    # Nettoyer
    import shutil
    if test_dir.exists():
        shutil.rmtree(test_dir)
    print("Test terminé et nettoyé")
