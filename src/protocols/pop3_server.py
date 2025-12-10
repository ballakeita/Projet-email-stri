"""
Serveur POP3 - Implémentation du protocole POP3 (Post Office Protocol v3)
Conforme à la RFC 1939
Version 3: Commandes basiques USER, PASS, STAT, LIST, RETR, QUIT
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


class POP3Session:
    """
    Gère une session POP3 avec un client
    """
    
    # États de la session POP3
    STATE_AUTHORIZATION = "AUTHORIZATION"
    STATE_TRANSACTION = "TRANSACTION"
    STATE_UPDATE = "UPDATE"
    
    def __init__(self, client_socket, client_address, storage):
        """
        Initialise une session POP3
        
        Args:
            client_socket: Socket du client connecté
            client_address: Adresse du client
            storage: Instance du système de stockage
        """
        self.socket = client_socket
        self.address = client_address
        self.storage = storage
        self.logger = logging.getLogger('POP3')
        
        # État de la session
        self.state = self.STATE_AUTHORIZATION
        self.username = None
        self.mailbox = None
        self.deleted_messages = set()
    
    def send_response(self, status, message):
        """
        Envoie une réponse au client
        
        Args:
            status (str): +OK ou -ERR
            message (str): Message de réponse
        """
        response = f"{status} {message}\r\n"
        self.socket.sendall(response.encode('utf-8'))
        self.logger.info(f">>> {status} {message}")
    
    def send_multiline_response(self, lines):
        """
        Envoie une réponse multi-lignes terminée par un point
        
        Args:
            lines (list): Liste de lignes à envoyer
        """
        for line in lines:
            # Doubler les points en début de ligne (byte stuffing)
            if line.startswith('.'):
                line = '.' + line
            self.socket.sendall(f"{line}\r\n".encode('utf-8'))
        
        # Terminer par un point seul
        self.socket.sendall(b".\r\n")
    
    def handle(self):
        """
        Gère la communication avec le client
        """
        self.logger.info(f"Nouvelle connexion de {self.address}")
        
        try:
            # Message de bienvenue
            self.send_response("+OK", f"{config.SERVER_NAME} POP3 Server Ready")
            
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
        Traite une commande POP3
        
        Args:
            line (str): Ligne de commande reçue
            
        Returns:
            bool: False pour fermer la connexion, True pour continuer
        """
        # Parser la commande
        parts = line.split(None, 1)
        if not parts:
            self.send_response("-ERR", "bad syntax")
            return True
        
        command = parts[0].upper()
        args = parts[1] if len(parts) > 1 else ""
        
        # Dispatcher selon l'état
        if self.state == self.STATE_AUTHORIZATION:
            return self.handle_authorization_command(command, args)
        elif self.state == self.STATE_TRANSACTION:
            return self.handle_transaction_command(command, args)
        else:
            self.send_response("-ERR", "invalid state")
            return False
    
    def handle_authorization_command(self, command, args):
        """Gère les commandes en état AUTHORIZATION"""
        if command == "USER":
            return self.handle_user(args)
        elif command == "PASS":
            return self.handle_pass(args)
        elif command == "QUIT":
            return self.handle_quit()
        else:
            self.send_response("-ERR", "command not available in this state")
            return True
    
    def handle_transaction_command(self, command, args):
        """Gère les commandes en état TRANSACTION"""
        handlers = {
            'STAT': self.handle_stat,
            'LIST': self.handle_list,
            'RETR': self.handle_retr,
            'DELE': self.handle_dele,
            'NOOP': self.handle_noop,
            'RSET': self.handle_rset,
            'QUIT': self.handle_quit,
        }
        
        handler = handlers.get(command)
        if handler:
            return handler(args)
        else:
            self.send_response("-ERR", "command not implemented")
            return True
    
    def handle_user(self, args):
        """Traite la commande USER"""
        if not args:
            self.send_response("-ERR", "syntax: USER username")
            return True
        
        self.username = args.strip()
        self.send_response("+OK", f"user {self.username} accepted")
        return True
    
    def handle_pass(self, args):
        """Traite la commande PASS"""
        if not self.username:
            self.send_response("-ERR", "send USER first")
            return True
        
        # Pour Version 1-3, pas de vraie authentification
        # On accepte tout mot de passe
        password = args.strip() if args else ""
        
        # Créer la boîte mail
        self.mailbox = Mailbox(self.username, self.storage)
        
        # Passer en mode TRANSACTION
        self.state = self.STATE_TRANSACTION
        
        count = self.mailbox.get_count()
        size = self.mailbox.get_total_size()
        
        self.send_response("+OK", f"mailbox locked and ready, {count} messages ({size} octets)")
        return True
    
    def handle_stat(self, args):
        """Traite la commande STAT"""
        count = self.mailbox.get_count()
        size = self.mailbox.get_total_size()
        self.send_response("+OK", f"{count} {size}")
        return True
    
    def handle_list(self, args):
        """Traite la commande LIST"""
        if args:
            # LIST d'un message spécifique
            try:
                msg_num = int(args)
                email = self.mailbox.get_email(msg_num)
                
                if email and msg_num not in self.deleted_messages:
                    self.send_response("+OK", f"{msg_num} {email.size}")
                else:
                    self.send_response("-ERR", "no such message")
            except ValueError:
                self.send_response("-ERR", "invalid message number")
        else:
            # LIST de tous les messages
            emails = self.mailbox.get_emails()
            total_size = sum(e.size for i, e in enumerate(emails, 1) 
                           if i not in self.deleted_messages)
            
            self.send_response("+OK", f"{len(emails)} messages ({total_size} octets)")
            
            # Envoyer la liste
            lines = []
            for i, email in enumerate(emails, 1):
                if i not in self.deleted_messages:
                    lines.append(f"{i} {email.size}")
            
            self.send_multiline_response(lines)
        
        return True
    
    def handle_retr(self, args):
        """Traite la commande RETR"""
        if not args:
            self.send_response("-ERR", "syntax: RETR message-number")
            return True
        
        try:
            msg_num = int(args)
            
            if msg_num in self.deleted_messages:
                self.send_response("-ERR", "message deleted")
                return True
            
            email = self.mailbox.get_email(msg_num)
            
            if email:
                self.send_response("+OK", f"{email.size} octets")
                
                # Envoyer le contenu de l'email
                lines = email.to_eml_format().split('\n')
                self.send_multiline_response(lines)
            else:
                self.send_response("-ERR", "no such message")
        
        except ValueError:
            self.send_response("-ERR", "invalid message number")
        
        return True
    
    def handle_dele(self, args):
        """Traite la commande DELE (Version 4)"""
        if not args:
            self.send_response("-ERR", "syntax: DELE message-number")
            return True
        
        try:
            msg_num = int(args)
            
            if msg_num in self.deleted_messages:
                self.send_response("-ERR", "message already deleted")
                return True
            
            email = self.mailbox.get_email(msg_num)
            
            if email:
                self.deleted_messages.add(msg_num)
                self.send_response("+OK", f"message {msg_num} deleted")
            else:
                self.send_response("-ERR", "no such message")
        
        except ValueError:
            self.send_response("-ERR", "invalid message number")
        
        return True
    
    def handle_noop(self, args):
        """Traite la commande NOOP"""
        self.send_response("+OK", "")
        return True
    
    def handle_rset(self, args):
        """Traite la commande RSET"""
        self.deleted_messages.clear()
        self.send_response("+OK", "")
        return True
    
    def handle_quit(self):
        """Traite la commande QUIT"""
        if self.state == self.STATE_TRANSACTION:
            # Appliquer les suppressions
            for msg_num in sorted(self.deleted_messages, reverse=True):
                self.mailbox.delete_email(msg_num)
            
            self.send_response("+OK", f"{config.SERVER_NAME} POP3 server signing off")
        else:
            self.send_response("+OK", "goodbye")
        
        return False


class POP3Server:
    """
    Serveur POP3 principal
    """
    
    def __init__(self, host=config.POP3_HOST, port=config.POP3_PORT):
        """
        Initialise le serveur POP3
        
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
        logger = logging.getLogger('POP3')
        logger.setLevel(logging.INFO)
        
        # Handler console
        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.INFO)
        formatter = logging.Formatter('[%(asctime)s] [POP3] %(message)s', 
                                     datefmt='%H:%M:%S')
        console_handler.setFormatter(formatter)
        logger.addHandler(console_handler)
        
        return logger
    
    def start(self):
        """Démarre le serveur POP3"""
        self.running = True
        
        # Créer le socket serveur
        server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        server_socket.bind((self.host, self.port))
        server_socket.listen(config.POP3_MAX_CONNECTIONS)
        
        self.logger.info(f"Serveur POP3 démarré sur {self.host}:{self.port}")
        self.logger.info("En attente de connexions...")
        
        try:
            while self.running:
                # Accepter les connexions
                client_socket, client_address = server_socket.accept()
                
                # Créer un thread pour gérer le client
                session = POP3Session(client_socket, client_address, self.storage)
                client_thread = threading.Thread(target=session.handle)
                client_thread.daemon = True
                client_thread.start()
        
        except KeyboardInterrupt:
            self.logger.info("\nArrêt du serveur...")
        
        finally:
            server_socket.close()
            self.logger.info("Serveur POP3 arrêté")
    
    def stop(self):
        """Arrête le serveur POP3"""
        self.running = False


if __name__ == "__main__":
    # Démarrer le serveur en standalone
    config.ensure_directories()
    server = POP3Server()
    server.start()
