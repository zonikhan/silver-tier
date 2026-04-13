#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Orchestrator - Master process for AI Employee (Bronze Tier)

This script:
1. Starts and monitors all watcher processes
2. Processes items in Needs_Action folder using Claude Code
3. Updates Dashboard.md with current status
4. Handles the Ralph Wiggum persistence loop

Usage:
    python orchestrator.py [vault_path] [--watchers-only]
    
Example:
    python orchestrator.py ./AI_Employee_Vault
    python orchestrator.py ./AI_Employee_Vault --watchers-only
"""

import os
import sys
import time
import signal
import logging
import subprocess
from pathlib import Path
from datetime import datetime
from typing import Optional, List, Dict


class Orchestrator:
    """
    Main orchestrator for the AI Employee system.
    
    Coordinates watchers, Claude Code processing, and dashboard updates.
    """
    
    def __init__(self, vault_path: str):
        """
        Initialize the orchestrator.
        
        Args:
            vault_path: Path to the Obsidian vault
        """
        self.vault_path = Path(vault_path)
        self.scripts_dir = self.vault_path / 'scripts'
        self.watchers_dir = self.vault_path.parent / 'watchers'
        
        # Folders
        self.needs_action = self.vault_path / 'Needs_Action'
        self.done = self.vault_path / 'Done'
        self.plans = self.vault_path / 'Plans'
        self.approved = self.vault_path / 'Approved'
        self.logs = self.vault_path / 'Logs'
        
        # Ensure all folders exist
        for folder in [self.needs_action, self.done, self.plans, self.approved, self.logs]:
            folder.mkdir(parents=True, exist_ok=True)
        
        # Setup logging
        self.logger = logging.getLogger('Orchestrator')
        self.logger.setLevel(logging.INFO)
        
        log_file = self.logs / f'orchestrator_{datetime.now().strftime("%Y-%m-%d")}.log'
        file_handler = logging.FileHandler(log_file)
        file_handler.setFormatter(logging.Formatter(
            '%(asctime)s - %(levelname)s - %(message)s'
        ))
        self.logger.addHandler(file_handler)
        
        # Watcher processes
        self.watcher_processes: Dict[str, subprocess.Popen] = {}
        
        # State
        self.running = False
        
        # Setup signal handlers
        signal.signal(signal.SIGINT, self._signal_handler)
        signal.signal(signal.SIGTERM, self._signal_handler)
    
    def _signal_handler(self, signum, frame):
        """Handle shutdown signals."""
        self.logger.info('Received shutdown signal')
        self.running = False
    
    def start_watchers(self, watchers_only: bool = False):
        """
        Start all watcher processes.
        
        Args:
            watchers_only: If True, only start watchers without Claude processing
        """
        self.logger.info('Starting watchers')
        print('🚀 Starting AI Employee Watchers...')
        
        # Start filesystem watcher
        watcher_script = self.watchers_dir / 'filesystem_watcher.py'
        if watcher_script.exists():
            cmd = [sys.executable, str(watcher_script), str(self.vault_path)]
            try:
                proc = subprocess.Popen(
                    cmd,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    text=True
                )
                self.watcher_processes['filesystem'] = proc
                print(f'  ✓ Filesystem Watcher started (PID: {proc.pid})')
                self.logger.info(f'Filesystem Watcher started with PID {proc.pid}')
            except Exception as e:
                self.logger.error(f'Failed to start Filesystem Watcher: {e}')
                print(f'  ✗ Filesystem Watcher failed: {e}')
        else:
            print(f'  ⚠ Watcher script not found: {watcher_script}')
        
        print()
        
        if watchers_only:
            print('Running in watchers-only mode. Claude processing disabled.')
            return
        
        # Start Claude processing loop
        self._process_with_claude()
    
    def _process_with_claude(self):
        """
        Process items in Needs_Action using Claude Code.
        
        This implements a simplified Ralph Wiggum loop for Bronze tier.
        """
        self.logger.info('Starting Claude processing loop')
        print('🤖 Starting Claude Code processing loop...')
        print('   Press Ctrl+C to stop\n')
        
        while self.running:
            try:
                # Check for items to process
                items = list(self.needs_action.glob('*.md'))
                
                if items:
                    print(f'📋 Found {len(items)} item(s) to process')
                    
                    for item in items:
                        self._process_single_item(item)
                else:
                    print('⏸️  No items to process. Waiting...')
                
                # Update dashboard
                self._update_dashboard()
                
                # Wait before next check
                for _ in range(60):  # Check every second for 60 seconds
                    if not self.running:
                        break
                    time.sleep(1)
                    
            except Exception as e:
                self.logger.error(f'Error in processing loop: {e}')
                print(f'  ✗ Error: {e}')
                time.sleep(5)
        
        self.logger.info('Claude processing loop stopped')
    
    def _process_single_item(self, item: Path):
        """
        Process a single item using Claude Code.
        
        Args:
            item: Path to the item file
        """
        self.logger.info(f'Processing item: {item.name}')
        print(f'  Processing: {item.name}')
        
        # Create a plan file first
        plan_file = self.plans / f'PLAN_{item.stem}.md'
        plan_content = f'''---
created: {datetime.now().isoformat()}
source: {item.name}
status: in_progress
---

# Plan for: {item.name}

## Objective
Process the item and complete required actions.

## Steps
- [ ] Read and understand the item
- [ ] Determine required actions
- [ ] Execute actions (or request approval)
- [ ] Log actions taken
- [ ] Move item to /Done

## Notes
*Add notes here as you work*

## Actions Taken
*Will be filled by Claude*

---
*Created by Orchestrator*
'''
        plan_file.write_text(plan_content, encoding='utf-8')
        
        # In a real implementation, we would call Claude Code here
        # For Bronze tier, we create a placeholder showing how it would work
        
        claude_prompt = f'''
You are processing an item from the AI Employee Needs_Action folder.

Vault Path: {self.vault_path.absolute()}
Item File: {item.absolute()}
Plan File: {plan_file.absolute()}

Instructions:
1. Read the item file at: {item.absolute()}
2. Read the Company Handbook at: {self.vault_path / 'Company_Handbook.md'}
3. Create/update the plan file at: {plan_file.absolute()}
4. Take appropriate actions based on the item type
5. For any sensitive actions (payments, new contacts), create an approval file
6. When complete, move the item to /Done and update the plan

Use the Ralph Wiggum pattern - keep working until the task is fully complete.
'''
        
        # Save the prompt for manual Claude invocation
        prompt_file = self.scripts_dir / f'claude_prompt_{item.stem}.txt'
        prompt_file.write_text(claude_prompt, encoding='utf-8')
        
        print(f'    ✓ Created plan: {plan_file.name}')
        print(f'    ✓ Created Claude prompt: {prompt_file.name}')
        
        # Log the processing
        self._log_action('process_item', str(item.name), 'success')
    
    def _update_dashboard(self):
        """Update the Dashboard.md with current status."""
        dashboard = self.vault_path / 'Dashboard.md'
        
        if not dashboard.exists():
            return
        
        # Count items
        pending = len(list(self.needs_action.glob('*.md')))
        in_progress = len(list(self.plans.glob('*.md')))
        awaiting_approval = len(list(self.approved.glob('*.md')))
        
        # Read current dashboard
        content = dashboard.read_text(encoding='utf-8')
        
        # Update stats
        content = self._update_yaml_value(content, 'last_updated', datetime.now().isoformat())
        
        # Update Quick Stats table
        stats_table = f'''| Metric | Value |
|--------|-------|
| **Pending Tasks** | {pending} |
| **In Progress** | {in_progress} |
| **Completed Today** | 0 |
| **Awaiting Approval** | {awaiting_approval} |'''
        
        # Simple replacement (in production, use proper markdown parsing)
        if '| **Pending Tasks** |' in content:
            lines = content.split('\n')
            new_lines = []
            in_stats = False
            for line in lines:
                if line.strip() == '## 📊 Quick Stats':
                    in_stats = True
                    new_lines.append(line)
                elif in_stats and line.startswith('| Metric'):
                    new_lines.append(stats_table)
                    in_stats = False
                elif not in_stats or not line.startswith('|'):
                    new_lines.append(line)
            content = '\n'.join(new_lines)
        
        dashboard.write_text(content, encoding='utf-8')
        self.logger.debug('Dashboard updated')
    
    def _update_yaml_value(self, content: str, key: str, value: str) -> str:
        """Update a YAML frontmatter value."""
        lines = content.split('\n')
        new_lines = []
        for line in lines:
            if line.startswith(f'{key}:'):
                new_lines.append(f'{key}: {value}')
            else:
                new_lines.append(line)
        return '\n'.join(new_lines)
    
    def _log_action(self, action_type: str, target: str, result: str, details: Optional[dict] = None):
        """
        Log an action to the logs folder.
        
        Args:
            action_type: Type of action (e.g., 'process_item', 'send_email')
            target: What the action targeted
            result: Outcome (success, failure, pending)
            details: Additional details to log
        """
        log_entry = {
            'timestamp': datetime.now().isoformat(),
            'action_type': action_type,
            'actor': 'orchestrator',
            'target': target,
            'result': result,
        }
        if details:
            log_entry.update(details)
        
        log_file = self.logs / f'{datetime.now().strftime("%Y-%m-%d")}.jsonl'
        
        import json
        with open(log_file, 'a', encoding='utf-8') as f:
            f.write(json.dumps(log_entry) + '\n')
    
    def stop_watchers(self):
        """Stop all watcher processes."""
        self.logger.info('Stopping watchers')
        print('🛑 Stopping watchers...')
        
        for name, proc in self.watcher_processes.items():
            if proc.poll() is None:  # Still running
                proc.terminate()
                try:
                    proc.wait(timeout=5)
                    print(f'  ✓ {name} stopped')
                except subprocess.TimeoutExpired:
                    proc.kill()
                    print(f'  ✓ {name} killed')
        
        self.watcher_processes.clear()
        print('All watchers stopped')
    
    def run(self, watchers_only: bool = False):
        """
        Run the orchestrator.
        
        Args:
            watchers_only: If True, only start watchers without Claude processing
        """
        self.running = True
        self.start_watchers(watchers_only)
        
        # Keep watcher processes alive
        if watchers_only:
            while self.running:
                all_dead = True
                for name, proc in self.watcher_processes.items():
                    if proc.poll() is None:
                        all_dead = False
                    else:
                        self.logger.warning(f'{name} died, restarting...')
                        # Restart logic would go here
                
                if all_dead and self.watcher_processes:
                    self.logger.warning('All watchers dead, exiting')
                    break
                
                time.sleep(5)
        
        self.stop_watchers()


def main():
    """Main entry point."""
    import argparse
    
    parser = argparse.ArgumentParser(description='AI Employee Orchestrator')
    parser.add_argument('vault_path', nargs='?', default='./AI_Employee_Vault',
                       help='Path to the Obsidian vault')
    parser.add_argument('--watchers-only', action='store_true',
                       help='Only start watchers, skip Claude processing')
    
    args = parser.parse_args()
    
    vault_path = Path(args.vault_path)
    if not vault_path.exists():
        print(f'Error: Vault path does not exist: {vault_path}')
        sys.exit(1)
    
    orchestrator = Orchestrator(str(vault_path))
    orchestrator.run(watchers_only=args.watchers_only)


if __name__ == '__main__':
    main()
