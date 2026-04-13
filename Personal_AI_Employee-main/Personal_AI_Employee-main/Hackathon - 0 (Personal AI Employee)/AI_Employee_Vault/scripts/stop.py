#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Stop AI Employee - Bronze Tier

Stops all running watchers and orchestrator processes.

Usage:
    python stop.py
"""

import sys
import subprocess


def stop_process(pattern: str, description: str) -> bool:
    """Stop processes matching a pattern."""
    try:
        # On Windows, use taskkill
        result = subprocess.run(
            f'taskkill /F /FI "WINDOWTITLE eq *{pattern}*" 2>nul',
            shell=True,
            capture_output=True
        )
        
        # Also try by image name
        subprocess.run(
            f'taskkill /F /IM python.exe /FI "WINDOWTITLE eq *{pattern}*" 2>nul',
            shell=True,
            capture_output=True
        )
        
        print(f'  ✓ Stopped: {description}')
        return True
    except Exception as e:
        print(f'  ✗ Failed to stop {description}: {e}')
        return False


def main():
    """Stop all AI Employee processes."""
    print('🛑 Stopping AI Employee...')
    print()
    
    stopped = []
    
    # Stop orchestrator
    if stop_process('orchestrator.py', 'Orchestrator'):
        stopped.append('Orchestrator')
    
    # Stop watchers
    if stop_process('filesystem_watcher.py', 'Filesystem Watcher'):
        stopped.append('Filesystem Watcher')
    
    if stop_process('gmail_watcher.py', 'Gmail Watcher'):
        stopped.append('Gmail Watcher')
    
    if stop_process('whatsapp_watcher.py', 'WhatsApp Watcher'):
        stopped.append('WhatsApp Watcher')
    
    print()
    if stopped:
        print(f'✅ Stopped {len(stopped)} process(es):')
        for name in stopped:
            print(f'   - {name}')
    else:
        print('⚠️  No AI Employee processes found running')
    
    print()
    print('Note: If processes are still running, you can also:')
    print('  - Close the terminal windows')
    print('  - Use Task Manager to end Python processes')


if __name__ == '__main__':
    main()
