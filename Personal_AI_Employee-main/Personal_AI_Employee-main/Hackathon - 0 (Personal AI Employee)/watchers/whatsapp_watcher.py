#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
WhatsApp Watcher - Monitors WhatsApp Web for new messages using Playwright.
"""

import sys
import time
from pathlib import Path
from datetime import datetime
from typing import Optional, List

try:
    from playwright.sync_api import sync_playwright, Page, TimeoutError as PlaywrightTimeout
    PLAYWRIGHT_AVAILABLE = True
except ImportError:
    PLAYWRIGHT_AVAILABLE = False

sys.path.insert(0, str(Path(__file__).parent))
from base_watcher import BaseWatcher


class WhatsAppWatcher(BaseWatcher):
    WHATSAPP_WEB_URL = 'https://web.whatsapp.com'

    def __init__(self, vault_path: str, check_interval: int = 30,
                 monitored_contacts: Optional[List[str]] = None,
                 headless: bool = False):
        super().__init__(vault_path, check_interval)
        self.monitored_contacts = monitored_contacts or []
        self.headless = headless
        self.processed_messages: set = set()
        self.playwright = None
        self.browser = None
        self.page = None
        self._load_processed_messages()

    def _load_processed_messages(self):
        registry_file = self.logs / 'processed_whatsapp.txt'
        if registry_file.exists():
            for line in registry_file.read_text().strip().split('\n'):
                if line.strip():
                    self.processed_messages.add(line.strip())

    def _save_processed_messages(self):
        registry_file = self.logs / 'processed_whatsapp.txt'
        registry_file.write_text('\n'.join(self.processed_messages))

    def initialize_playwright(self) -> bool:
        if not PLAYWRIGHT_AVAILABLE:
            return False
        try:
            self.playwright = sync_playwright().start()
            self.browser = self.playwright.chromium.launch(
                headless=self.headless,
                args=['--no-sandbox', '--disable-setuid-sandbox', '--disable-dev-shm-usage']
            )
            context = self.browser.new_context(viewport={'width': 1280, 'height': 720})
            self.page = context.new_page()
            print('✅ Playwright initialized')
            return True
        except Exception as e:
            print(f'❌ Failed to initialize Playwright: {e}')
            return False

    def login(self) -> bool:
        try:
            print('📱 Navigating to WhatsApp Web...')
            self.page.goto(self.WHATSAPP_WEB_URL, wait_until='networkidle')
            print('⏳ Waiting for WhatsApp Web to load...')
            print('   If QR code appears, please scan with your phone')
            try:
                self.page.wait_for_selector('[data-testid="chat-list"]', timeout=60000)
                print('✅ WhatsApp Web loaded and logged in')
                return True
            except PlaywrightTimeout:
                self.page.wait_for_selector('[data-testid="chat-list"]', timeout=120000)
                print('✅ WhatsApp Web logged in')
                return True
        except Exception as e:
            print(f'❌ Login failed: {e}')
            return False

    def check_for_updates(self) -> list:
        if not self.page:
            return []
        new_messages = []
        try:
            chat_items = self.page.query_selector_all('[data-testid="chat-list"] > div')
            for chat in chat_items[:10]:
                try:
                    contact_elem = chat.query_selector('[data-testid="chat-list"] [dir="auto"]')
                    if not contact_elem:
                        continue
                    contact = contact_elem.inner_text()
                    if self.monitored_contacts and contact not in self.monitored_contacts:
                        continue
                    unread_badge = chat.query_selector('[data-testid="unread-message-badge"]')
                    if not unread_badge:
                        continue
                    unread_count_text = unread_badge.inner_text()
                    message_elem = chat.query_selector('[data-testid="chat-list"] span[dir="auto"]')
                    last_message = message_elem.inner_text() if message_elem else ''
                    time_elem = chat.query_selector('span[title]')
                    timestamp = time_elem.get_attribute('title') if time_elem else ''
                    msg_id = f'{contact}_{timestamp}'
                    if msg_id not in self.processed_messages:
                        message_data = {'contact': contact, 'message': last_message, 'timestamp': timestamp, 'unread_count': unread_count_text, 'id': msg_id}
                        new_messages.append(message_data)
                        self.processed_messages.add(msg_id)
                        self._save_processed_messages()
                except Exception:
                    continue
        except Exception as e:
            print(f'  ✗ Error checking WhatsApp: {e}')
        return new_messages

    def create_action_file(self, message_data: dict) -> Path:
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        safe_contact = self.sanitize_filename(message_data.get('contact', 'Unknown')[:30])
        priority = self._determine_priority(message_data)
        content = f'''---
type: whatsapp_message
source: whatsapp
contact: {message_data.get('contact')}
message_id: {message_data.get('id')}
received: {self.get_timestamp()}
priority: {priority}
status: pending
---

# 💬 New WhatsApp Message

## Message Details
- **From**: {message_data.get('contact')}
- **Priority**: {priority.upper()}

## Message Content
```text
{message_data.get('message', '[No content preview]')}
```

## 📋 Required Actions
- [ ] Read and understand the message
- [ ] Draft response (WhatsApp style - concise)
- [ ] Move to /Done when complete

---
*Created by WhatsApp Watcher v0.2 (Silver Tier)*
'''
        action_filename = f'WHATSAPP_{safe_contact}_{timestamp}.md'
        action_path = self.needs_action / action_filename
        action_path.write_text(content, encoding='utf-8')
        return action_path

    def _determine_priority(self, message_data: dict) -> str:
        message = message_data.get('message', '').lower()
        if any(kw in message for kw in ['emergency', 'urgent', 'asap', 'call me']): return 'P0'
        if any(kw in message for kw in ['client', 'meeting', 'deadline']): return 'P1'
        return 'P2'

    def run(self):
        print('🚀 Starting WhatsApp Watcher...')
        if not self.initialize_playwright():
            print('❌ Failed to initialize Playwright. Exiting.')
            return
        try:
            if not self.login():
                print('❌ Failed to login to WhatsApp Web. Exiting.')
                return
            super().run()
        finally:
            self.cleanup()

    def cleanup(self):
        if self.browser:
            self.browser.close()
        if self.playwright:
            self.playwright.stop()
        print('👋 WhatsApp Watcher closed')


def main():
    if len(sys.argv) < 2:
        print('Usage: python whatsapp_watcher.py <vault_path> [check_interval]')
        sys.exit(1)
    vault_path = Path(sys.argv[1])
    check_interval = int(sys.argv[2]) if len(sys.argv) > 2 else 30
    if not vault_path.exists():
        print(f'❌ Vault path does not exist: {vault_path}')
        sys.exit(1)
    watcher = WhatsAppWatcher(str(vault_path), check_interval)
    watcher.run()


if __name__ == '__main__':
    main()
