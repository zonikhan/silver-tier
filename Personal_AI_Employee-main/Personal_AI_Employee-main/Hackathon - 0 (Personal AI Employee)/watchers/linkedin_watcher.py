#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
LinkedIn Watcher - Monitors LinkedIn for notifications and messages (Simple version).
"""

import sys
import json
from pathlib import Path
from datetime import datetime
from typing import Optional, List

sys.path.insert(0, str(Path(__file__).parent))
from base_watcher import BaseWatcher


class LinkedInWatcher(BaseWatcher):
    def __init__(self, vault_path: str, check_interval: int = 120,
                 linkedin_data_path: Optional[str] = None):
        super().__init__(vault_path, check_interval)
        self.linkedin_data_path = Path(linkedin_data_path) if linkedin_data_path else None
        self.processed_items: set = set()
        self._load_processed_items()

    def _load_processed_items(self):
        registry_file = self.logs / 'processed_linkedin.txt'
        if registry_file.exists():
            for line in registry_file.read_text().strip().split('\n'):
                if line.strip():
                    self.processed_items.add(line.strip())

    def _save_processed_items(self):
        registry_file = self.logs / 'processed_linkedin.txt'
        registry_file.write_text('\n'.join(self.processed_items))

    def check_for_updates(self) -> list:
        new_notifications = []
        if self.linkedin_data_path and self.linkedin_data_path.exists():
            notifications_file = self.linkedin_data_path / 'Notifications.csv'
            messages_file = self.linkedin_data_path / 'Messages.json'
            if notifications_file.exists():
                notifications = self._parse_notifications_csv(notifications_file)
                for notif in notifications:
                    item_id = f"notif_{notif.get('id', '')}"
                    if item_id not in self.processed_items:
                        notif['type'] = 'notification'
                        new_notifications.append(notif)
                        self.processed_items.add(item_id)
            if messages_file.exists():
                messages = self._parse_messages_json(messages_file)
                for msg in messages:
                    item_id = f"msg_{msg.get('id', '')}"
                    if item_id not in self.processed_items:
                        msg['type'] = 'message'
                        new_notifications.append(msg)
                        self.processed_items.add(item_id)
        inbox_linkedin = self.inbox.glob('linkedin_*.json')
        for file_path in inbox_linkedin:
            item_id = f"file_{file_path.name}"
            if item_id not in self.processed_items:
                try:
                    data = json.loads(file_path.read_text(encoding='utf-8'))
                    data['source_file'] = file_path.name
                    data['type'] = 'manual_import'
                    new_notifications.append(data)
                    self.processed_items.add(item_id)
                except json.JSONDecodeError:
                    pass
        self._save_processed_items()
        return new_notifications

    def _parse_notifications_csv(self, file_path: Path) -> List[dict]:
        notifications = []
        try:
            content = file_path.read_text(encoding='utf-8')
            lines = content.strip().split('\n')
            if len(lines) < 2:
                return notifications
            for line in lines[1:]:
                parts = line.split(',')
                if len(parts) >= 3:
                    notifications.append({
                        'id': f"{len(notifications)}",
                        'date': parts[0] if len(parts) > 0 else '',
                        'from': parts[1] if len(parts) > 1 else '',
                        'subject': parts[2] if len(parts) > 2 else '',
                        'content': ','.join(parts[3:]) if len(parts) > 3 else ''
                    })
        except Exception:
            pass
        return notifications[-10:]

    def _parse_messages_json(self, file_path: Path) -> List[dict]:
        messages = []
        try:
            data = json.loads(file_path.read_text(encoding='utf-8'))
            if isinstance(data, list):
                for conversation in data:
                    if 'messages' in conversation:
                        for msg in conversation['messages'][-5:]:
                            messages.append({
                                'id': f"{len(messages)}",
                                'from': msg.get('sender', {}).get('name', 'Unknown'),
                                'content': msg.get('content', ''),
                                'timestamp': msg.get('timestamp', ''),
                                'conversation': conversation.get('conversation', {}).get('name', '')
                            })
        except Exception:
            pass
        return messages

    def create_action_file(self, notification_data: dict) -> Path:
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        notif_type = notification_data.get('type', 'unknown')
        safe_from = self.sanitize_filename(str(notification_data.get('from', 'Unknown'))[:30])
        priority = self._determine_priority(notification_data)
        content = f'''---
type: linkedin_{notif_type}
source: linkedin
from: {notification_data.get('from', 'Unknown')}
received: {self.get_timestamp()}
priority: {priority}
status: pending
---

# 💼 LinkedIn {notif_type.title()}

## Details
- **From**: {notification_data.get('from', 'Unknown')}
- **Type**: {notif_type}
- **Priority**: {priority.upper()}

## Content
```text
{notification_data.get('content', '[No content]')}
```

## 📋 Required Actions
- [ ] Review the LinkedIn {notif_type}
- [ ] Determine if response/action is needed
- [ ] Move to /Done when complete

---
*Created by LinkedIn Watcher v0.2 (Silver Tier)*
'''
        action_filename = f'LINKEDIN_{safe_from}_{timestamp}.md'
        action_path = self.needs_action / action_filename
        action_path.write_text(content, encoding='utf-8')
        return action_path

    def _determine_priority(self, notification_data: dict) -> str:
        content = str(notification_data.get('content', '')).lower()
        notif_type = notification_data.get('type', '')
        if notif_type == 'message': return 'P1'
        if any(kw in content for kw in ['job', 'opportunity', 'hiring']): return 'P2'
        return 'P3'

    def run(self):
        print(f'👁️  {self.__class__.__name__} started (checking every {self.check_interval}s)')
        print(f'📁 Vault: {self.vault_path.absolute()}')
        print(f'📤 Output: {self.needs_action.absolute()}')
        print('Press Ctrl+C to stop\n')
        try:
            while True:
                try:
                    items = self.check_for_updates()
                    for item in items:
                        filepath = self.create_action_file(item)
                        print(f'  ✓ Created: {filepath.name}')
                except Exception as e:
                    print(f'  ✗ Error: {e}')
                import time
                time.sleep(self.check_interval)
        except KeyboardInterrupt:
            print('\n👋 Watcher stopped')


def main():
    if len(sys.argv) < 2:
        print('Usage: python linkedin_watcher.py <vault_path> [check_interval]')
        sys.exit(1)
    vault_path = Path(sys.argv[1])
    check_interval = int(sys.argv[2]) if len(sys.argv) > 2 else 120
    if not vault_path.exists():
        print(f'❌ Vault path does not exist: {vault_path}')
        sys.exit(1)
    watcher = LinkedInWatcher(str(vault_path), check_interval)
    watcher.run()


if __name__ == '__main__':
    main()
