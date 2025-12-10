"""
Classe Mailbox - Représente une boîte mail utilisateur
Gère les opérations sur une boîte mail spécifique
"""

from pathlib import Path
from typing import List, Optional
from .email import Email
from .storage import Storage


class Mailbox:
    """
    Représente une boîte mail pour un utilisateur
    """
    
    def __init__(self, email_address: str, storage: Storage):
        """
        Initialise une boîte mail
        
        Args:
            email_address (str): Adresse email de l'utilisateur
            storage (Storage): Instance du système de stockage
        """
        self.email_address = email_address.replace('<', '').replace('>', '').strip()
        self.storage = storage
        self._emails_cache = None
    
    def add_email(self, email: Email) -> bool:
        """
        Ajoute un email à la boîte mail
        
        Args:
            email (Email): L'email à ajouter
            
        Returns:
            bool: True si ajouté avec succès
        """
        try:
            self.storage.save_email(email)
            self._emails_cache = None  # Invalider le cache
            return True
        except Exception as e:
            print(f"Erreur lors de l'ajout de l'email: {e}")
            return False
    
    def get_emails(self, force_reload: bool = False) -> List[Email]:
        """
        Récupère tous les emails de la boîte
        
        Args:
            force_reload (bool): Force le rechargement depuis le disque
            
        Returns:
            List[Email]: Liste des emails
        """
        if self._emails_cache is None or force_reload:
            self._emails_cache = self.storage.get_emails(self.email_address)
        return self._emails_cache
    
    def get_email(self, index: int) -> Optional[Email]:
        """
        Récupère un email spécifique par son numéro
        
        Args:
            index (int): Numéro de l'email (1-based)
            
        Returns:
            Optional[Email]: L'email ou None
        """
        return self.storage.get_email_by_index(self.email_address, index)
    
    def get_count(self) -> int:
        """
        Retourne le nombre d'emails dans la boîte
        
        Returns:
            int: Nombre d'emails
        """
        return len(self.get_emails())
    
    def get_total_size(self) -> int:
        """
        Retourne la taille totale de la boîte mail en octets
        
        Returns:
            int: Taille totale en octets
        """
        stats = self.storage.get_mailbox_stats(self.email_address)
        return stats['total_size']
    
    def delete_email(self, index: int) -> bool:
        """
        Supprime un email de la boîte (Version 4)
        
        Args:
            index (int): Numéro de l'email à supprimer
            
        Returns:
            bool: True si supprimé avec succès
        """
        success = self.storage.delete_email(self.email_address, index)
        if success:
            self._emails_cache = None  # Invalider le cache
        return success
    
    def exists(self) -> bool:
        """
        Vérifie si la boîte mail existe
        
        Returns:
            bool: True si elle existe
        """
        return self.storage.mailbox_exists(self.email_address)
    
    def get_stats(self) -> dict:
        """
        Récupère les statistiques de la boîte mail
        
        Returns:
            dict: Statistiques
        """
        stats = self.storage.get_mailbox_stats(self.email_address)
        return {
            'address': self.email_address,
            'email_count': stats['count'],
            'total_size': stats['total_size'],
            'exists': self.exists()
        }
    
    def __str__(self) -> str:
        """Représentation textuelle de la boîte mail"""
        return f"Mailbox({self.email_address}, {self.get_count()} emails)"
    
    def __repr__(self) -> str:
        """Représentation technique de la boîte mail"""
        return self.__str__()


if __name__ == "__main__":
    # Test de la classe Mailbox
    from pathlib import Path
    
    # Créer un stockage de test
    test_dir = Path("test_mailboxes")
    storage = Storage(test_dir)
    
    # Créer une boîte mail
    mailbox = Mailbox("user@test.com", storage)
    
    # Ajouter un email
    email = Email(
        sender="sender@test.com",
        recipient="user@test.com",
        data="Subject: Test\n\nCeci est un test."
    )
    mailbox.add_email(email)
    
    # Afficher les stats
    print(mailbox)
    print(f"Statistiques: {mailbox.get_stats()}")
    
    # Nettoyer
    import shutil
    if test_dir.exists():
        shutil.rmtree(test_dir)
    print("Test terminé")
