#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Start AI Employee - Bronze Tier

Starts all watchers and the orchestrator for the AI Employee system.

Usage:
    python start.py [vault_path]
    
Example:
    python start.py ./AI_Employee_Vault
"""

import os
import sys
import subprocess
import time
from pathlib import Path


def main():
    """Start the AI Employee system."""
    if len(sys.argv) < 2:
        vault_path = Path('./AI_Employee_Vault')
    else:
        vault_path = Path(sys.argv[1])
    
    if not vault_path.exists():
        print(f'❌ Vault path does not exist: {vault_path}')
        print()
        print('Create a vault first:')
        print('  mkdir AI_Employee_Vault')
        print('  mkdir AI_Employee_Vault\\Inbox')
        print('  mkdir AI_Employee_Vault\\Needs_Action')
        print('  mkdir AI_Employee_Vault\\Done')
        sys.exit(1)
    
    print('🚀 AI Employee - Bronze Tier')
    print('=' * 50)
    print(f'Vault: {vault_path.absolute()}')
    print()
    
    # Check for watchers directory
    watchers_dir = vault_path.parent / 'watchers'
    if not watchers_dir.exists():
        print(f'❌ Watchers directory not found: {watchers_dir}')
        sys.exit(1)
    
    # Start the orchestrator (which starts watchers)
    orchestrator_script = vault_path / 'scripts' / 'orchestrator.py'
    
    if not orchestrator_script.exists():
        print(f'❌ Orchestrator script not found: {orchestrator_script}')
        sys.exit(1)
    
    print('Starting Orchestrator...')
    print()
    
    try:
        subprocess.run([sys.executable, str(orchestrator_script), str(vault_path)])
    except KeyboardInterrupt:
        print('\n👋 AI Employee stopped')
    except Exception as e:
        print(f'❌ Error: {e}')
        sys.exit(1)


if __name__ == '__main__':
    main()
