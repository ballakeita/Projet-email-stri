#!/usr/bin/env python3
# Test simple pour la Version 1 (SMTP: MAIL, RCPT, DATA)
# Script autonome : ne dépend pas du reste du projet.
# Il écrit un message dans mailboxes/<sender>/sent/ et dans mailboxes/<recipient>/received/

import os
import sys
from datetime import datetime

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
MAILBOXES_DIR = os.path.join(BASE_DIR, 'mailboxes')


def ensure_dir(path):
    os.makedirs(path, exist_ok=True)


def make_filename(prefix, other_party):
    ts = datetime.utcnow().strftime('%Y%m%dT%H%M%SZ')
    safe_other = other_party.replace('@', '_at_').replace('/', '_')
    return f"{ts}_{prefix}_with_{safe_other}.eml"


def format_eml(sender, recipient, subject, body):
    now = datetime.utcnow().strftime('%a, %d %b %Y %H:%M:%S +0000')
    return f"From: {sender}\nTo: {recipient}\nDate: {now}\nSubject: {subject}\n\n{body}\n"


def write_sent(sender, recipient, subject, body):
    # Crée le dossier mailboxes/<sender>/sent/ et y écrit le fichier
    sender_dir = os.path.join(MAILBOXES_DIR, sender)
    sent_dir = os.path.join(sender_dir, 'sent')
    ensure_dir(sent_dir)
    filename = make_filename('sent', recipient)
    path = os.path.join(sent_dir, filename)
    with open(path, 'w', encoding='utf-8') as f:
        f.write(format_eml(sender, recipient, subject, body))
    return path


def write_received(recipient, sender, subject, body):
    # Crée le dossier mailboxes/<recipient>/received/ et y écrit le fichier
    recipient_dir = os.path.join(MAILBOXES_DIR, recipient)
    recv_dir = os.path.join(recipient_dir, 'received')
    ensure_dir(recv_dir)
    filename = make_filename('received', sender)
    path = os.path.join(recv_dir, filename)
    with open(path, 'w', encoding='utf-8') as f:
        f.write(format_eml(sender, recipient, subject, body))
    return path


def interactive_send():
    print('--- Test V1 SMTP simple (simulation) ---')
    sender = input('From: ').strip() or 'sender@example.com'
    recipient = input('To: ').strip() or 'recipient@example.com'
    subject = input('Subject: ').strip() or 'Test message'
    print('Enter body, end with a single line containing only a dot (.):')
    lines = []
    while True:
        line = sys.stdin.readline()
        if not line:
            break
        line = line.rstrip('\n')
        if line == '.':
            break
        lines.append(line)
    body = '\n'.join(lines) or 'Ceci est un message de test.'

    sent_path = write_sent(sender, recipient, subject, body)
    recv_path = write_received(recipient, sender, subject, body)

    print('\nMessage simulé envoyé.')
    print('Fichier envoyé (sender sent folder):', sent_path)
    print('Fichier reçu (recipient received folder):', recv_path)


if __name__ == '__main__':
    interactive_send()
