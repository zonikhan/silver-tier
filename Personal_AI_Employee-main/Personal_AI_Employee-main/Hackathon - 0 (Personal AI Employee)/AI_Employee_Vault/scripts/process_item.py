#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Process Item with Claude Code

This script processes a single item from Needs_Action using Claude Code.
It implements the Ralph Wiggum persistence loop for Bronze tier.

Usage:
    python process_item.py <vault_path> <item_filename>
    
Example:
    python process_item.py ./AI_Employee_Vault FILE_test_20260316_120000.md
"""

import os
import sys
import subprocess
import time
from pathlib import Path
from datetime import datetime


def main():
    """Process an item with Claude Code."""
    if len(sys.argv) < 3:
        print('Usage: python process_item.py <vault_path> <item_filename>')
        print('Example: python process_item.py ./AI_Employee_Vault FILE_test.md')
        sys.exit(1)
    
    vault_path = Path(sys.argv[1])
    item_filename = sys.argv[2]
    
    item_file = vault_path / 'Needs_Action' / item_filename
    
    if not item_file.exists():
        print(f'Error: Item file not found: {item_file}')
        sys.exit(1)
    
    # Read the item
    item_content = item_file.read_text(encoding='utf-8')
    
    # Read the Company Handbook
    handbook_path = vault_path / 'Company_Handbook.md'
    if handbook_path.exists():
        handbook_content = handbook_path.read_text(encoding='utf-8')
    else:
        handbook_content = 'No company handbook found.'
    
    # Create plan file
    plan_file = vault_path / 'Plans' / f'PLAN_{Path(item_filename).stem}.md'
    plan_content = f'''---
created: {datetime.now().isoformat()}
source: {item_filename}
status: in_progress
---

# Plan for: {item_filename}

## Objective
Process the item and complete required actions.

## Steps
- [ ] Read and understand the item
- [ ] Determine required actions
- [ ] Execute actions (or request approval)
- [ ] Log actions taken
- [ ] Move item to /Done when complete

## Notes

## Actions Taken

---
*Created by process_item.py*
'''
    plan_file.write_text(plan_content, encoding='utf-8')
    
    print(f'📋 Processing: {item_filename}')
    print(f'📄 Plan created: {plan_file.name}')
    print()
    print('To process with Claude Code, run:')
    print()
    print(f'  cd "{vault_path.absolute()}"')
    print(f'  claude "Process the item in Needs_Action/{item_filename} following the Company Handbook rules. Update the plan file at Plans/{plan_file.name} as you work. When complete, move the item to /Done."')
    print()
    print('Or use the Ralph Wiggum loop for autonomous processing:')
    print()
    print(f'  claude "Process {item_filename} completely. Follow Company Handbook rules. Create approval files for sensitive actions. Move to /Done when finished."')
    print()


if __name__ == '__main__':
    main()
