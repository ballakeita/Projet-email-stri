"""
Classe Email - Représente un message électronique
Gère la structure et les métadonnées d'un email
"""

from datetime import datetime
from typing import Optional
import json


class Email:
    """
    Représente un email avec ses métadonnées et son contenu
    """
    
    def __init__(self, sender: str = "", recipient: str = "", data: str = ""):
        """
        Initialise un nouvel email
        
        Args:
            sender (str): Adresse de l'expéditeur
            recipient (str): Adresse du destinataire
            data (str): Contenu complet de l'email
        """
        self.sender = sender
        self.recipient = recipient
        self.data = data
        self.date = datetime.now()
        self.subject = self._extract_subject()
        self.size = len(data.encode('utf-8'))
        
    def _extract_subject(self) -> str:
        """
        Extrait le sujet de l'email depuis les headers
        
        Returns:
            str: Le sujet de l'email ou "No Subject"
        """
        if not self.data:
            return "No Subject"
            
        lines = self.data.split('\n')
        for line in lines:
            if line.lower().startswith('subject:'):
                return line.split(':', 1)[1].strip()
        return "No Subject"
    
    def to_eml_format(self) -> str:
        """
        Convertit l'email au format .eml (RFC 5322)
        
        Returns:
            str: Email au format EML
        """
        # Vérifier si les headers sont déjà présents dans data
        has_from = 'from:' in self.data.lower()
        has_to = 'to:' in self.data.lower()
        has_date = 'date:' in self.data.lower()
        
        headers = []
        
        # Ajouter les headers manquants
        if not has_from and self.sender:
            headers.append(f"From: {self.sender}")
        if not has_to and self.recipient:
            headers.append(f"To: {self.recipient}")
        if not has_date:
            headers.append(f"Date: {self.date.strftime('%a, %d %b %Y %H:%M:%S %z')}")
        
        # Combiner les headers ajoutés avec le contenu original
        if headers:
            return '\n'.join(headers) + '\n' + self.data
        else:
            return self.data
    
    def to_dict(self) -> dict:
        """
        Convertit l'email en dictionnaire pour la sérialisation
        
        Returns:
            dict: Représentation en dictionnaire
        """
        return {
            'sender': self.sender,
            'recipient': self.recipient,
            'subject': self.subject,
            'date': self.date.isoformat(),
            'size': self.size
        }
    
    @classmethod
    def from_eml_file(cls, filepath: str) -> 'Email':
        """
        Charge un email depuis un fichier .eml
        
        Args:
            filepath (str): Chemin vers le fichier .eml
            
        Returns:
            Email: Instance d'email chargée
        """
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Parser les headers basiques
        lines = content.split('\n')
        sender = ""
        recipient = ""
        
        for line in lines:
            if line.lower().startswith('from:'):
                sender = line.split(':', 1)[1].strip()
            elif line.lower().startswith('to:'):
                recipient = line.split(':', 1)[1].strip()
        
        return cls(sender=sender, recipient=recipient, data=content)
    
    def __str__(self) -> str:
        """Représentation textuelle de l'email"""
        return f"Email(from={self.sender}, to={self.recipient}, subject={self.subject})"
    
    def __repr__(self) -> str:
        """Représentation technique de l'email"""
        return self.__str__()


if __name__ == "__main__":
    # Test de la classe Email
    test_data = """Subject: Test Email
From: sender@example.com
To: recipient@example.com

Ceci est un email de test.
Avec plusieurs lignes.
"""
    
    email = Email(
        sender="sender@example.com",
        recipient="recipient@example.com",
        data=test_data
    )
    
    print(email)
    print(f"Sujet: {email.subject}")
    print(f"Taille: {email.size} octets")
    print("\n--- Format EML ---")
    print(email.to_eml_format())
