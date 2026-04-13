#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Test script for the Filesystem Watcher.

This script creates a test file in the Inbox folder and verifies
that the watcher creates the corresponding action file.

Usage:
    python test_watcher.py [vault_path]
    
Example:
    python test_watcher.py ./AI_Employee_Vault
"""

import sys
import time
import subprocess
import threading
from pathlib import Path
from datetime import datetime


def create_test_file(inbox_path: Path) -> Path:
    """Create a test file in the inbox."""
    test_file = inbox_path / f'test_file_{datetime.now().strftime("%Y%m%d_%H%M%S")}.txt'
    test_file.write_text('''This is a test file for the AI Employee.

This file was dropped into the Inbox folder to test the Filesystem Watcher.

The watcher should:
1. Detect this new file
2. Create an action file in Needs_Action
3. Include a preview of this content

Test timestamp: ''' + datetime.now().isoformat())
    return test_file


def check_action_file_created(needs_action_path: Path, test_filename: str, timeout: int = 10) -> bool:
    """Check if an action file referencing the test file was created."""
    start_time = time.time()
    
    while time.time() - start_time < timeout:
        for action_file in needs_action_path.glob('*.md'):
            content = action_file.read_text()
            if test_filename in content:
                return True, action_file
        time.sleep(0.5)
    
    return False, None


def main():
    """Run the watcher test."""
    if len(sys.argv) < 2:
        vault_path = Path('./AI_Employee_Vault')
    else:
        vault_path = Path(sys.argv[1])
    
    if not vault_path.exists():
        print(f'❌ Vault path does not exist: {vault_path.absolute()}')
        print('Run: mkdir AI_Employee_Vault')
        sys.exit(1)
    
    inbox_path = vault_path / 'Inbox'
    needs_action_path = vault_path / 'Needs_Action'
    
    # Ensure directories exist
    inbox_path.mkdir(parents=True, exist_ok=True)
    needs_action_path.mkdir(parents=True, exist_ok=True)
    
    print('🧪 AI Employee Watcher Test')
    print('=' * 50)
    print(f'Vault: {vault_path.absolute()}')
    print(f'Inbox: {inbox_path.absolute()}')
    print()
    
    # Step 1: Create test file
    print('Step 1: Creating test file in Inbox...')
    test_file = create_test_file(inbox_path)
    print(f'  ✓ Created: {test_file.name}')
    print()
    
    # Step 2: Check if watcher is running (optional)
    print('Step 2: Checking for watcher process...')
    result = subprocess.run(
        ['pgrep', '-f', 'filesystem_watcher.py'],
        capture_output=True, text=True
    )
    
    if result.returncode == 0:
        print('  ✓ Watcher is running')
        print('  Waiting for action file creation...')
        
        success, action_file = check_action_file_created(needs_action_path, test_file.name)
        
        if success:
            print(f'  ✓ Action file created: {action_file.name}')
            print()
            print('✅ TEST PASSED - Watcher is working correctly!')
            return 0
        else:
            print('  ✗ No action file created within timeout')
            print()
            print('❌ TEST FAILED - Watcher may not be running correctly')
            return 1
    else:
        print('  ⚠ Watcher is NOT running')
        print()
        print('To test the watcher:')
        print(f'  1. Run: python watchers/filesystem_watcher.py {vault_path}')
        print(f'  2. Drop a file into: {inbox_path}')
        print(f'  3. Check for action file in: {needs_action_path}')
        print()
        
        # Manual test - create action file directly
        print('Running manual test (without live watcher)...')
        from watchers.filesystem_watcher import FilesystemWatcher
        
        watcher = FilesystemWatcher(str(vault_path))
        action_file = watcher.create_action_file(test_file)
        
        if action_file.exists():
            print(f'  ✓ Action file created: {action_file.name}')
            print()
            print('✅ MANUAL TEST PASSED - Watcher logic works!')
            print()
            print('Note: For real-time monitoring, run the watcher as a background process.')
            return 0
        else:
            print('  ✗ Failed to create action file')
            print()
            print('❌ TEST FAILED')
            return 1


if __name__ == '__main__':
    sys.exit(main())
