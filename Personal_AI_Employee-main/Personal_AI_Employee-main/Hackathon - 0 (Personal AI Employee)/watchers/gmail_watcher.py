#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Gmail Watcher - Monitors Gmail for new emails using Google API.
"""

import os
import sys
import base64
from pathlib import Path
from datetime import datetime
from typing import Optional, List

try:
    from google.auth.transport.requests import Request
    from google.oauth2.credentials import Credentials
    from google_auth_oauthlib.flow import InstalledAppFlow
    from googleapiclient.discovery import build
    from googleapiclient.errors import HttpError
    GMAIL_AVAILABLE = True
except ImportError:
    GMAIL_AVAILABLE = False

sys.path.insert(0, str(Path(__file__).parent))
from base_watcher import BaseWatcher


class GmailWatcher(BaseWatcher):
    SCOPES = ['https://www.googleapis.com/auth/gmail.readonly']

    def __init__(self, vault_path: str, check_interval: int = 60, 
                 labels_to_monitor: Optional[List[str]] = None,
                 max_emails_per_check: int = 5):
        super().__init__(vault_path, check_interval)
        self.labels_to_monitor = labels_to_monitor or ['INBOX']
        self.max_emails_per_check = max_emails_per_check
        self.credentials_path = Path(__file__).parent.parent / 'credentials.json'
        self.token_path = Path(__file__).parent.parent / 'token.json'
        self.processed_email_ids: set = set()
        self.service = None
        self._load_processed_emails()

    def _load_processed_emails(self):
        registry_file = self.logs / 'processed_emails.txt'
        if registry_file.exists():
            for line in registry_file.read_text().strip().split('\n'):
                if line.strip():
                    self.processed_email_ids.add(line.strip())

    def _save_processed_emails(self):
        registry_file = self.logs / 'processed_emails.txt'
        registry_file.write_text('\n'.join(self.processed_email_ids))

    def authenticate(self) -> bool:
        if not GMAIL_AVAILABLE:
            return False
        if not self.credentials_path.exists():
            print(f'❌ credentials.json not found at {self.credentials_path}')
            return False
        try:
            creds = None
            if self.token_path.exists():
                creds = Credentials.from_authorized_user_file(str(self.token_path), self.SCOPES)
            if not creds or not creds.valid:
                if creds and creds.expired and creds.refresh_token:
                    creds.refresh(Request())
                else:
                    flow = InstalledAppFlow.from_client_secrets_file(str(self.credentials_path), self.SCOPES)
                    creds = flow.run_local_server(port=8080, open_browser=True)
                with open(self.token_path, 'w') as token:
                    token.write(creds.to_json())
            self.service = build('gmail', 'v1', credentials=creds)
            print('✅ Gmail authentication successful')
            return True
        except Exception as e:
            print(f'❌ Authentication failed: {e}')
            return False

    def check_for_updates(self) -> list:
        if not self.service:
            return []
        new_emails = []
        try:
            for label in self.labels_to_monitor:
                results = self.service.users().messages().list(
                    userId='me', labelIds=[label],
                    maxResults=self.max_emails_per_check, q='is:unread'
                ).execute()
                messages = results.get('messages', [])
                for msg in messages:
                    msg_id = msg['id']
                    if msg_id not in self.processed_email_ids:
                        message = self.service.users().messages().get(userId='me', id=msg_id, format='full').execute()
                        email_data = self._parse_email(message)
                        email_data['id'] = msg_id
                        new_emails.append(email_data)
                        self.processed_email_ids.add(msg_id)
                        self._save_processed_emails()
                        self.service.users().messages().modify(userId='me', id=msg_id, body={'removeLabelIds': ['UNREAD']})
        except HttpError as error:
            print(f'  ✗ Gmail API error: {error}')
        return new_emails[:self.max_emails_per_check]

    def _parse_email(self, message: dict) -> dict:
        headers = message.get('payload', {}).get('headers', [])
        email_data = {'id': message.get('id'), 'subject': '', 'from': '', 'to': '', 'date': '', 'body': '', 'attachments': [], 'labels': message.get('labelIds', [])}
        for header in headers:
            name = header.get('name', '').lower()
            value = header.get('value', '')
            if name == 'subject': email_data['subject'] = value
            elif name == 'from': email_data['from'] = value
            elif name == 'to': email_data['to'] = value
            elif name == 'date': email_data['date'] = value
        email_data['body'] = self._extract_body(message)
        parts = message.get('payload', {}).get('parts', [])
        for part in parts:
            if part.get('filename'):
                email_data['attachments'].append(part.get('filename'))
        return email_data

    def _extract_body(self, message: dict) -> str:
        body = ''
        try:
            parts = message.get('payload', {}).get('parts', [])
            if parts:
                for part in parts:
                    mime_type = part.get('mimeType', '')
                    body_data = part.get('body', {}).get('data', '')
                    if body_data:
                        decoded = base64.urlsafe_b64decode(body_data).decode('utf-8')
                        if mime_type == 'text/plain':
                            body = decoded
                            break
                        elif mime_type == 'text/html' and not body:
                            body = decoded
        except Exception as e:
            body = f'[Could not extract body: {e}]'
        return body

    def create_action_file(self, email_data: dict) -> Path:
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        safe_subject = self.sanitize_filename(email_data.get('subject', 'No Subject')[:50])
        safe_from = self.sanitize_filename(email_data.get('from', 'Unknown')[:30])
        priority = self._determine_priority(email_data)
        content = f'''---
type: email
source: gmail
email_id: {email_data.get('id')}
from: {email_data.get('from')}
to: {email_data.get('to')}
subject: {email_data.get('subject')}
date: {email_data.get('date')}
received: {self.get_timestamp()}
priority: {priority}
status: pending
---

# 📧 New Email Received

## Email Details
- **From**: {email_data.get('from')}
- **Subject**: {email_data.get('subject')}
- **Priority**: {priority.upper()}

## Email Body
```text
{email_data.get('body', '[No content]')}
```

## 📋 Required Actions
- [ ] Read and understand the email
- [ ] Draft response if needed
- [ ] Create approval request for sensitive actions
- [ ] Move to /Done when complete

---
*Created by Gmail Watcher v0.2 (Silver Tier)*
'''
        action_filename = f'EMAIL_{safe_from}_{safe_subject}_{timestamp}.md'
        action_path = self.needs_action / action_filename
        action_path.write_text(content, encoding='utf-8')
        return action_path

    def _determine_priority(self, email_data: dict) -> str:
        subject = email_data.get('subject', '').lower()
        if any(kw in subject for kw in ['emergency', 'urgent', 'asap']): return 'P0'
        if any(kw in subject for kw in ['unsubscribe', 'promotion', 'sale']): return 'P4'
        return 'P2'

    def run(self):
        print('🔐 Authenticating with Gmail...')
        if not self.authenticate():
            print('❌ Gmail authentication failed. Exiting.')
            return
        super().run()


def main():
    if len(sys.argv) < 2:
        print('Usage: python gmail_watcher.py <vault_path> [check_interval]')
        sys.exit(1)
    vault_path = Path(sys.argv[1])
    check_interval = int(sys.argv[2]) if len(sys.argv) > 2 else 60
    if not vault_path.exists():
        print(f'❌ Vault path does not exist: {vault_path}')
        sys.exit(1)
    watcher = GmailWatcher(str(vault_path), check_interval)
    watcher.run()


if __name__ == '__main__':
    main()
