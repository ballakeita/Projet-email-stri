"""
Permet d'importer facilement les classes du module core
"""

from .email import Email
from .mailbox import Mailbox
from .storage import Storage

__all__ = ['Email', 'Mailbox', 'Storage']
