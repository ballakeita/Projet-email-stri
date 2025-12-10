"""
Permet d'importer facilement les serveurs
"""

from .smtp_server import SMTPServer
from .pop3_server import POP3Server

__all__ = ['SMTPServer', 'POP3Server']
