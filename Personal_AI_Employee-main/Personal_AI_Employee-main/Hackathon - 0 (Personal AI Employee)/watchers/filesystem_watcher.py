#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
File System Watcher - Monitors Inbox folder for new files.

This watcher detects files dropped into the Inbox folder and creates
action files in Needs_Action for Claude Code to process.

Usage:
    python filesystem_watcher.py <vault_path> [check_interval_seconds]
    
Example:
    python filesystem_watcher.py ./AI_Employee_Vault 5
"""

import sys
import hashlib
import time
from pathlib import Path
from datetime import datetime
from typing import Dict, List


class FilesystemWatcher:
    """
    Watches the Inbox folder for new files using polling.
    
    When a file is dropped into the Inbox, creates an action file
    in Needs_Action for Claude Code to process.
    """
    
    def __init__(self, vault_path: str, check_interval: int = 5):
        """
        Initialize the filesystem watcher.
        
        Args:
            vault_path: Path to the Obsidian vault root
            check_interval: Seconds between checks (default: 5)
        """
        self.vault_path = Path(vault_path)
        self.inbox = self.vault_path / 'Inbox'
        self.needs_action = self.vault_path / 'Needs_Action'
        self.logs = self.vault_path / 'Logs'
        self.check_interval = check_interval
        
        # Ensure directories exist
        self.inbox.mkdir(parents=True, exist_ok=True)
        self.needs_action.mkdir(parents=True, exist_ok=True)
        self.logs.mkdir(parents=True, exist_ok=True)
        
        # Track processed files by hash
        self.processed_files: Dict[str, str] = {}
        
        # Load previously processed files
        self._load_processed_files()
        
        print(f'👁️  Filesystem Watcher initialized')
        print(f'   Inbox: {self.inbox.absolute()}')
        print(f'   Needs_Action: {self.needs_action.absolute()}')
        print(f'   Check interval: {check_interval}s')
        print()
    
    def _load_processed_files(self):
        """Load the processed files registry."""
        registry_file = self.logs / 'processed_files.txt'
        if registry_file.exists():
            for line in registry_file.read_text().strip().split('\n'):
                if '|' in line:
                    file_hash, filename = line.split('|', 1)
                    self.processed_files[file_hash] = filename
    
    def _save_processed_files(self):
        """Save the processed files registry."""
        registry_file = self.logs / 'processed_files.txt'
        content = '\n'.join(f'{h}|{f}' for h, f in self.processed_files.items())
        registry_file.write_text(content)
    
    def _calculate_hash(self, file_path: Path) -> str:
        """Calculate MD5 hash of a file."""
        hash_md5 = hashlib.md5()
        try:
            with open(file_path, 'rb') as f:
                for chunk in iter(lambda: f.read(4096), b''):
                    hash_md5.update(chunk)
            return hash_md5.hexdigest()
        except Exception as e:
            return f'error_{e}'
    
    def _log(self, message: str, level: str = 'INFO'):
        """Log a message."""
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        log_entry = f'[{timestamp}] [{level}] {message}'
        print(log_entry)
        
        # Also write to log file
        log_file = self.logs / f'watcher_{datetime.now().strftime("%Y-%m-%d")}.log'
        with open(log_file, 'a', encoding='utf-8') as f:
            f.write(log_entry + '\n')
    
    def check_inbox(self) -> List[Path]:
        """
        Check the Inbox folder for new files.
        
        Returns:
            List of new file paths to process
        """
        new_files = []
        
        for file_path in self.inbox.glob('*'):
            if file_path.is_file() and not file_path.name.startswith('.'):
                file_hash = self._calculate_hash(file_path)
                
                if file_hash not in self.processed_files:
                    new_files.append(file_path)
                    self.processed_files[file_hash] = file_path.name
                    self._save_processed_files()
        
        return new_files
    
    def create_action_file(self, file_path: Path) -> Path:
        """
        Create a markdown action file for the dropped file.
        
        Args:
            file_path: Path to the dropped file
            
        Returns:
            Path to the created action file
        """
        # Get file metadata
        stat = file_path.stat()
        file_size = stat.st_size
        file_type = self._get_file_type(file_path.suffix)
        
        # Generate action file content
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        safe_name = self._sanitize_filename(file_path.stem)
        
        content = f'''---
type: file_drop
source: filesystem
original_name: {file_path.name}
file_size: {file_size} bytes
file_type: {file_type}
received: {datetime.now().isoformat()}
priority: normal
status: pending
---

# 📄 File Drop for Processing

## File Information
- **Original Name**: `{file_path.name}`
- **Type**: {file_type}
- **Size**: {self._format_size(file_size)}
- **Received**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

## Content Preview

'''
        
        # Add content preview for text files
        text_extensions = ['.txt', '.md', '.json', '.csv', '.xml', '.log', '.py', '.js']
        if file_path.suffix.lower() in text_extensions:
            try:
                preview = file_path.read_text(encoding='utf-8', errors='replace')[:1000]
                content += f'```text\n{preview}\n'
                if len(preview) >= 1000:
                    content += '...(truncated)\n'
                content += '```\n\n'
            except Exception as e:
                content += f'*Could not preview: {e}*\n\n'
        else:
            content += '*Preview not available for this file type*\n\n'
        
        content += f'''## 📋 Required Actions

- [ ] Review the file content above
- [ ] Determine what action is needed
- [ ] Execute the action or create approval request
- [ ] Log all actions taken
- [ ] Move this file to /Done when complete

## 📝 Actions Taken

*Claude Code will document actions here*

## 🔗 Related Files

- Plan: `Plans/PLAN_{safe_name}_{timestamp}.md`

---
*Created by Filesystem Watcher v0.1 (Bronze Tier)*
'''
        
        # Create action file path
        action_filename = f'FILE_{safe_name}_{timestamp}.md'
        action_path = self.needs_action / action_filename
        
        # Write action file
        action_path.write_text(content, encoding='utf-8')
        
        return action_path
    
    def _get_file_type(self, suffix: str) -> str:
        """Get human-readable file type."""
        type_map = {
            '.txt': 'Text Document',
            '.md': 'Markdown Document',
            '.pdf': 'PDF Document',
            '.doc': 'Word Document',
            '.docx': 'Word Document',
            '.xls': 'Excel Spreadsheet',
            '.xlsx': 'Excel Spreadsheet',
            '.csv': 'CSV Data',
            '.json': 'JSON Data',
            '.xml': 'XML Data',
            '.png': 'PNG Image',
            '.jpg': 'JPEG Image',
            '.jpeg': 'JPEG Image',
            '.gif': 'GIF Image',
            '.svg': 'SVG Image',
            '.py': 'Python Script',
            '.js': 'JavaScript File',
            '.html': 'HTML Document',
        }
        return type_map.get(suffix.lower(), 'Unknown File Type')
    
    def _sanitize_filename(self, name: str) -> str:
        """Sanitize a string for use as a filename."""
        invalid_chars = '<>:"/\\|？*'
        for char in invalid_chars:
            name = name.replace(char, '_')
        return name.strip()
    
    def _format_size(self, size_bytes: int) -> str:
        """Format file size in human-readable format."""
        for unit in ['B', 'KB', 'MB', 'GB']:
            if size_bytes < 1024:
                return f'{size_bytes:.1f} {unit}'
            size_bytes /= 1024
        return f'{size_bytes:.1f} TB'
    
    def run(self):
        """Main run loop - continuously checks for new files."""
        self._log('Starting Filesystem Watcher')
        print('🚀 Filesystem Watcher started')
        print('   Drop files into the Inbox folder to create action items')
        print('   Press Ctrl+C to stop\n')
        
        try:
            while True:
                # Check for new files
                new_files = self.check_inbox()
                
                for file_path in new_files:
                    self._log(f'Detected new file: {file_path.name}')
                    
                    try:
                        action_file = self.create_action_file(file_path)
                        self._log(f'✅ Created action file: {action_file.name}')
                        print(f'   ✓ {file_path.name} → {action_file.name}')
                    except Exception as e:
                        self._log(f'Error creating action file: {e}', 'ERROR')
                        print(f'   ✗ Error: {e}')
                
                time.sleep(self.check_interval)
                
        except KeyboardInterrupt:
            self._log('Watcher stopped by user')
            print('\n👋 Watcher stopped')


def main():
    """Main entry point."""
    if len(sys.argv) < 2:
        print('Usage: python filesystem_watcher.py <vault_path> [check_interval]')
        print('Example: python filesystem_watcher.py ./AI_Employee_Vault 5')
        sys.exit(1)
    
    vault_path = sys.argv[1]
    check_interval = int(sys.argv[2]) if len(sys.argv) > 2 else 5
    
    # Validate vault path
    if not Path(vault_path).exists():
        print(f'❌ Vault path does not exist: {vault_path}')
        sys.exit(1)
    
    watcher = FilesystemWatcher(vault_path, check_interval)
    watcher.run()


if __name__ == '__main__':
    main()
