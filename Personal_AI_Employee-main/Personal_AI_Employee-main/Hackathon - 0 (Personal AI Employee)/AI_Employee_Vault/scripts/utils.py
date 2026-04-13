#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AI Employee Utilities - Common operations

Usage:
    python utils.py <command> [args]
    
Commands:
    status          - Show current system status
    clean           - Move all completed items to Done
    dashboard       - Update dashboard statistics
    logs            - Show recent logs
    test            - Run system test
"""

import sys
import json
from pathlib import Path
from datetime import datetime


def get_vault_path():
    """Get vault path from argument or default."""
    if len(sys.argv) > 2:
        return Path(sys.argv[2])
    return Path('./AI_Employee_Vault')


def cmd_status(vault: Path):
    """Show current system status."""
    print('📊 AI Employee Status')
    print('=' * 50)
    print(f'Vault: {vault.absolute()}')
    print()
    
    # Count files in each folder
    folders = {
        '📥 Inbox': 'Inbox',
        '⏳ Needs Action': 'Needs_Action',
        '📋 Plans': 'Plans',
        '✅ Approved': 'Approved',
        '✅ Done': 'Done',
        '📊 Logs': 'Logs',
    }
    
    for label, folder in folders.items():
        folder_path = vault / folder
        if folder_path.exists():
            count = len(list(folder_path.glob('*.md')))
            print(f'{label}: {count} file(s)')
        else:
            print(f'{label}: Folder not found')
    
    print()
    
    # Show recent logs
    logs_folder = vault / 'Logs'
    if logs_folder.exists():
        today = datetime.now().strftime('%Y-%m-%d')
        log_file = logs_folder / f'{today}.jsonl'
        if log_file.exists():
            with open(log_file, 'r') as f:
                lines = f.readlines()
                print(f"📝 Today's Log Entries: {len(lines)}")
                for line in lines[-5:]:  # Last 5 entries
                    entry = json.loads(line)
                    print(f"   - {entry.get('action_type', 'unknown')}: {entry.get('result', 'unknown')}")
        else:
            print("📝 Today's Log: No entries yet")


def cmd_clean(vault: Path):
    """Move processed items to Done."""
    print('🧹 Cleaning up processed items...')
    print()
    
    needs_action = vault / 'Needs_Action'
    done = vault / 'Done'
    
    moved = 0
    for item in needs_action.glob('*.md'):
        content = item.read_text()
        # Check if item has been processed (has corresponding plan in Done or has completion marker)
        plan_file = vault / 'Plans' / f'PLAN_{item.stem}.md'
        if plan_file.exists():
            plan_content = plan_file.read_text()
            if '[x]' in plan_content or 'status: completed' in plan_content:
                # Move to Done
                item.rename(done / item.name)
                plan_file.rename(done / plan_file.name)
                moved += 1
                print(f'  ✓ Moved: {item.name}')
    
    print()
    print(f'✅ Moved {moved} item(s) to Done')


def cmd_dashboard(vault: Path):
    """Update dashboard statistics."""
    print('📊 Updating Dashboard...')
    
    dashboard = vault / 'Dashboard.md'
    if not dashboard.exists():
        print('❌ Dashboard.md not found')
        return
    
    # Count items
    counts = {}
    for folder in ['Inbox', 'Needs_Action', 'Plans', 'Approved', 'Done']:
        folder_path = vault / folder
        counts[folder] = len(list(folder_path.glob('*.md'))) if folder_path.exists() else 0
    
    # Update dashboard content
    content = dashboard.read_text()
    content = content.replace('last_updated: ', f'last_updated: {datetime.now().isoformat()}')
    
    dashboard.write_text(content)
    print('✅ Dashboard updated')
    print()
    print('Current counts:')
    for folder, count in counts.items():
        print(f'  {folder}: {count}')


def cmd_logs(vault: Path):
    """Show recent logs."""
    print('📝 Recent Logs')
    print('=' * 50)
    
    logs_folder = vault / 'Logs'
    if not logs_folder.exists():
        print('No logs folder found')
        return
    
    # Show today's logs
    today = datetime.now().strftime('%Y-%m-%d')
    log_file = logs_folder / f'{today}.jsonl'
    
    if not log_file.exists():
        print('No log entries for today')
        return
    
    with open(log_file, 'r') as f:
        for line in f:
            entry = json.loads(line)
            timestamp = entry.get('timestamp', 'unknown')[:19]
            action = entry.get('action_type', 'unknown')
            target = entry.get('target', 'unknown')
            result = entry.get('result', 'unknown')
            print(f'{timestamp} | {action:20} | {target:30} | {result}')


def cmd_test(vault: Path):
    """Run system test."""
    print('🧪 AI Employee System Test')
    print('=' * 50)
    print()
    
    errors = []
    
    # Check required folders
    required_folders = ['Inbox', 'Needs_Action', 'Done', 'Plans', 'Approved', 'Logs', 'scripts']
    for folder in required_folders:
        folder_path = vault / folder
        if folder_path.exists():
            print(f'✓ Folder: {folder}')
        else:
            print(f'✗ Missing folder: {folder}')
            errors.append(f'Missing folder: {folder}')
    
    print()
    
    # Check required files
    required_files = [
        'Dashboard.md',
        'Company_Handbook.md',
        'Business_Goals.md',
        'scripts/orchestrator.py',
        'scripts/start.py',
    ]
    
    for file in required_files:
        file_path = vault / file
        if file_path.exists():
            print(f'✓ File: {file}')
        else:
            print(f'✗ Missing file: {file}')
            errors.append(f'Missing file: {file}')
    
    print()
    
    # Check watchers directory
    watchers_dir = vault.parent / 'watchers'
    if watchers_dir.exists():
        print(f'✓ Watchers directory: {watchers_dir}')
        for watcher in ['base_watcher.py', 'filesystem_watcher.py']:
            watcher_path = watchers_dir / watcher
            if watcher_path.exists():
                print(f'  ✓ {watcher}')
            else:
                print(f'  ✗ Missing: {watcher}')
                errors.append(f'Missing watcher: {watcher}')
    else:
        print(f'✗ Watchers directory not found: {watchers_dir}')
        errors.append('Watchers directory not found')
    
    print()
    
    if errors:
        print(f'❌ Test FAILED with {len(errors)} error(s):')
        for error in errors:
            print(f'   - {error}')
        return 1
    else:
        print('✅ All tests PASSED!')
        return 0


def main():
    """Main entry point."""
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    
    command = sys.argv[1]
    vault = get_vault_path()
    
    commands = {
        'status': cmd_status,
        'clean': cmd_clean,
        'dashboard': cmd_dashboard,
        'logs': cmd_logs,
        'test': cmd_test,
    }
    
    if command in commands:
        commands[command](vault)
    else:
        print(f'Unknown command: {command}')
        print(__doc__)
        sys.exit(1)


if __name__ == '__main__':
    sys.exit(main())
