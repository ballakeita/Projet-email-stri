"""
Serveur SMTP - Implémentation du protocole SMTP (Simple Mail Transfer Protocol)
Conforme à la RFC 5321
Version 1: Commandes basiques MAIL, RCPT, DATA, QUIT
"""

import socket
import threading
import logging
from pathlib import Path
import sys

# Ajouter le répertoire parent au path pour les imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from core.email import Email
from core.mailbox import Mailbox
from core.storage import Storage
import config


class SMTPSession:
    """
    Gère une session SMTP avec un client
    """
    
    def __init__(self, client_socket, client_address, storage):
        """
        Initialise une session SMTP
        
        Args:
            client_socket: Socket du client connecté
            client_address: Adresse du client
            storage: Instance du système de stockage
        """
        self.socket = client_socket
        self.address = client_address
        self.storage = storage
        self.logger = logging.getLogger('SMTP')
        
        # État de la session
        self.mail_from = None
        self.rcpt_to = []
        self.data_mode = False
        self.data_buffer = []
        
    def send_response(self, code, message):
        """
        Envoie une réponse au client
        
        Args:
            code (int): Code de réponse SMTP
            message (str): Message de réponse
        """
        response = f"{code} {message}\r\n"
        self.socket.sendall(response.encode('utf-8'))
        self.logger.info(f">>> {code} {message}")
    
    def handle(self):
        """
        Gère la communication avec le client
        """
        self.logger.info(f"Nouvelle connexion de {self.address}")
        
        try:
            # Message de bienvenue
            self.send_response(220, f"{config.SERVER_NAME} SMTP Service Ready")
            
            buffer = ""
            while True:
                # Recevoir les données du client
                data = self.socket.recv(1024).decode('utf-8')
                if not data:
                    break
                
                buffer += data
                
                # Traiter les lignes complètes
                while '\n' in buffer:
                    line, buffer = buffer.split('\n', 1)
                    line = line.strip()
                    
                    if not line:
                        continue
                    
                    self.logger.info(f"<<< {line}")
                    
                    # Traiter la commande
                    if not self.process_command(line):
                        break
        
        except Exception as e:
            self.logger.error(f"Erreur dans la session: {e}")
        
        finally:
            self.socket.close()
            self.logger.info(f"Connexion fermée avec {self.address}")
    
    def process_command(self, line):
        """
        Traite une commande SMTP
        
        Args:
            line (str): Ligne de commande reçue
            
        Returns:
            bool: False pour fermer la connexion, True pour continuer
        """
        # Mode DATA - collecter les lignes jusqu'au point seul
        if self.data_mode:
            if line == '.':
                # Fin des données
                self.data_mode = False
                return self.handle_data_end()
            else:
                # Ajouter la ligne au buffer
                self.data_buffer.append(line)
                return True
        
        # Parser la commande
        parts = line.split(None, 1)
        if not parts:
            self.send_response(500, "Error: bad syntax")
            return True
        
        command = parts[0].upper()
        args = parts[1] if len(parts) > 1 else ""
        
        # Dispatcher vers le handler approprié
        handlers = {
            'MAIL': self.handle_mail,
            'RCPT': self.handle_rcpt,
            'DATA': self.handle_data,
            'QUIT': self.handle_quit,
            'RSET': self.handle_rset,
            'NOOP': self.handle_noop,
        }
        
        handler = handlers.get(command)
        if handler:
            return handler(args)
        else:
            self.send_response(502, "Error: command not implemented")
            return True
    
    def handle_mail(self, args):
        """Traite la commande MAIL FROM"""
        if not args.upper().startswith('FROM:'):
            self.send_response(501, "Syntax: MAIL FROM:<address>")
            return True
        
        # Extraire l'adresse
        address = args[5:].strip()
        if not address:
            self.send_response(501, "Syntax: MAIL FROM:<address>")
            return True
        
        # Réinitialiser l'état
        self.mail_from = address
        self.rcpt_to = []
        self.data_buffer = []
        
        self.send_response(250, f"Ok: sender {address} accepted")
        return True
    
    def handle_rcpt(self, args):
        """Traite la commande RCPT TO"""
        if not self.mail_from:
            self.send_response(503, "Error: need MAIL command")
            return True
        
        if not args.upper().startswith('TO:'):
            self.send_response(501, "Syntax: RCPT TO:<address>")
            return True
        
        # Extraire l'adresse
        address = args[3:].strip()
        if not address:
            self.send_response(501, "Syntax: RCPT TO:<address>")
            return True
        
        # Ajouter le destinataire
        self.rcpt_to.append(address)
        self.send_response(250, f"Ok: recipient {address} accepted")
        return True
    
    def handle_data(self, args):
        """Traite la commande DATA"""
        if not self.mail_from:
            self.send_response(503, "Error: need MAIL command")
            return True
        
        if not self.rcpt_to:
            self.send_response(503, "Error: need RCPT command")
            return True
        
        # Entrer en mode DATA
        self.data_mode = True
        self.data_buffer = []
        self.send_response(354, "End data with <CR><LF>.<CR><LF>")
        return True
    
    def handle_data_end(self):
        """Traite la fin de la réception des données"""
        # Construire l'email
        data = '\n'.join(self.data_buffer)
        
        # Sauvegarder pour chaque destinataire
        for recipient in self.rcpt_to:
            email = Email(
                sender=self.mail_from,
                recipient=recipient,
                data=data
            )
            
            # Créer la boîte mail et sauvegarder
            mailbox = Mailbox(recipient, self.storage)
            if mailbox.add_email(email):
                self.logger.info(f"Email sauvegardé pour {recipient}")
            else:
                self.logger.error(f"Échec de sauvegarde pour {recipient}")
        
        self.send_response(250, "Ok: message accepted for delivery")
        
        # Réinitialiser l'état
        self.mail_from = None
        self.rcpt_to = []
        self.data_buffer = []
        
        return True
    
    def handle_quit(self, args):
        """Traite la commande QUIT"""
        self.send_response(221, f"{config.SERVER_NAME} closing connection")
        return False
    
    def handle_rset(self, args):
        """Traite la commande RSET (reset)"""
        self.mail_from = None
        self.rcpt_to = []
        self.data_buffer = []
        self.data_mode = False
        self.send_response(250, "Ok: reset")
        return True
    
    def handle_noop(self, args):
        """Traite la commande NOOP (no operation)"""
        self.send_response(250, "Ok")
        return True


class SMTPServer:
    """
    Serveur SMTP principal
    """
    
    def __init__(self, host=config.SMTP_HOST, port=config.SMTP_PORT):
        """
        Initialise le serveur SMTP
        
        Args:
            host (str): Adresse d'écoute
            port (int): Port d'écoute
        """
        self.host = host
        self.port = port
        self.storage = Storage(config.MAILBOXES_DIR)
        self.running = False
        self.logger = self._setup_logger()
        
    def _setup_logger(self):
        """Configure le logger"""
        logger = logging.getLogger('SMTP')
        logger.setLevel(logging.INFO)
        
        # Handler console
        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.INFO)
        formatter = logging.Formatter('[%(asctime)s] [SMTP] %(message)s', 
                                     datefmt='%H:%M:%S')
        console_handler.setFormatter(formatter)
        logger.addHandler(console_handler)
        
        return logger
    
    def start(self):
        """Démarre le serveur SMTP"""
        self.running = True
        
        # Créer le socket serveur
        server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        server_socket.bind((self.host, self.port))
        server_socket.listen(config.SMTP_MAX_CONNECTIONS)
        
        self.logger.info(f"Serveur SMTP démarré sur {self.host}:{self.port}")
        self.logger.info("En attente de connexions...")
        
        try:
            while self.running:
                # Accepter les connexions
                client_socket, client_address = server_socket.accept()
                
                # Créer un thread pour gérer le client
                session = SMTPSession(client_socket, client_address, self.storage)
                client_thread = threading.Thread(target=session.handle)
                client_thread.daemon = True
                client_thread.start()
        
        except KeyboardInterrupt:
            self.logger.info("\nArrêt du serveur...")
        
        finally:
            server_socket.close()
            self.logger.info("Serveur SMTP arrêté")
    
    def stop(self):
        """Arrête le serveur SMTP"""
        self.running = False


if __name__ == "__main__":
    # Démarrer le serveur en standalone
    config.ensure_directories()
    server = SMTPServer()
    server.start()
