#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AI Employee - Bronze Tier Main Runner

Complete flow:
1. Watcher detects file in Inbox → Creates file in Needs_Action
2. Qwen processes Needs_Action → Creates file in Plans
3. If approval needed → Creates file in Pending_Approval
4. After approval → Moves to Done

Usage:
    python run.py [demo|watch|process|full|status|clean]
"""

import sys
import os
import time
import shutil
from pathlib import Path
from datetime import datetime


# Get the vault path
SCRIPT_DIR = Path(__file__).parent
VAULT_PATH = SCRIPT_DIR


def log(message: str, icon: str = 'ℹ️'):
    """Print a log message."""
    timestamp = datetime.now().strftime('%H:%M:%S')
    print(f"[{timestamp}] {icon} {message}")


def ensure_folders():
    """Ensure all required folders exist."""
    folders = [
        'Inbox',
        'Needs_Action', 
        'Plans',
        'Pending_Approval',
        'Approved',
        'Rejected',
        'Done',
        'Logs',
    ]
    for folder in folders:
        (VAULT_PATH / folder).mkdir(parents=True, exist_ok=True)
    log("All folders verified", "✅")


# ============================================================================
# STEP 1: WATCHER - Creates files in Needs_Action when files appear in Inbox
# ============================================================================

def check_inbox_for_new_files() -> list:
    """
    Check Inbox folder for new files and create action files in Needs_Action.
    
    Returns:
        List of action files created
    """
    inbox = VAULT_PATH / 'Inbox'
    needs_action = VAULT_PATH / 'Needs_Action'
    logs = VAULT_PATH / 'Logs'
    
    # Track processed files
    registry_file = logs / 'processed_files.txt'
    processed = set()
    if registry_file.exists():
        processed = set(registry_file.read_text().strip().split('\n'))
    
    action_files_created = []
    
    for file_path in inbox.glob('*'):
        if file_path.is_file() and not file_path.name.startswith('.'):
            if file_path.name not in processed:
                log(f"Detected new file in Inbox: {file_path.name}", "📥")
                
                # Create action file
                action_file = create_action_file(file_path, needs_action)
                action_files_created.append(action_file)
                
                # Mark as processed
                processed.add(file_path.name)
                registry_file.write_text('\n'.join(processed))
                
                log(f"Created action file: {action_file.name}", "✅")
    
    return action_files_created


def create_action_file(source_file: Path, needs_action: Path) -> Path:
    """Create an action file in Needs_Action folder."""
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    safe_name = source_file.stem.replace(' ', '_').replace('-', '_')
    
    # Read source file content
    try:
        content = source_file.read_text(encoding='utf-8', errors='replace')
        preview = content[:800] + ('...(truncated)' if len(content) > 800 else '')
    except:
        content = "Could not read file content"
        preview = content
    
    action_content = f'''---
type: file_drop
source: inbox
original_file: {source_file.name}
received: {datetime.now().isoformat()}
status: pending
priority: normal
---

# 📄 Action Required: Process {source_file.name}

## File Information
- **Original File**: `{source_file.name}`
- **Received**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
- **Size**: {source_file.stat().st_size} bytes

## Content
```
{preview}
```

## Required Actions
- [ ] Review the content above
- [ ] Determine what action is needed
- [ ] Create a plan in Plans/ folder
- [ ] Execute actions or request approval
- [ ] Move to Done when complete

## Notes
*Add notes here*

---
*Created by AI Employee Watcher (Bronze Tier)*
'''
    
    action_filename = f'ACTION_{safe_name}_{timestamp}.md'
    action_path = needs_action / action_filename
    action_path.write_text(action_content, encoding='utf-8')
    
    return action_path


# ============================================================================
# STEP 2: QWEN PROCESSOR - Reads Needs_Action, Creates Plans
# ============================================================================

def process_needs_action_items():
    """
    Process all items in Needs_Action folder.
    Creates Plans and Approval files as needed.
    """
    needs_action = VAULT_PATH / 'Needs_Action'
    plans = VAULT_PATH / 'Plans'
    pending_approval = VAULT_PATH / 'Pending_Approval'
    
    action_files = list(needs_action.glob('*.md'))
    
    if not action_files:
        log("No items in Needs_Action to process", "😴")
        return [], []
    
    log(f"Found {len(action_files)} item(s) to process", "📋")
    
    plans_created = []
    approvals_created = []
    
    for action_file in action_files:
        log(f"Processing: {action_file.name}", "🤖")
        
        # Read the action file
        content = action_file.read_text(encoding='utf-8')
        
        # Parse frontmatter to get metadata
        original_file = extract_metadata(content, 'original_file', 'unknown')
        
        # STEP 2a: Check if plan already exists for this action
        existing_plan = find_existing_plan(plans, action_file.name)
        if existing_plan:
            log(f"  Plan already exists: {existing_plan.name}", "⏭️")
        else:
            # Create a new Plan file
            plan_file = create_plan_file(action_file, original_file, plans)
            plans_created.append(plan_file)
            log(f"  Created plan: {plan_file.name}", "📝")
        
        # STEP 2b: Check if approval is needed
        existing_approval = find_existing_approval(pending_approval, action_file.name)
        if existing_approval:
            log(f"  Approval already exists: {existing_approval.name}", "⏭️")
        elif needs_approval(content, original_file):
            approval_file = create_approval_file(action_file, original_file, pending_approval)
            approvals_created.append(approval_file)
            log(f"  Created approval request: {approval_file.name}", "⚠️")
    
    return plans_created, approvals_created


def find_existing_plan(plans_folder: Path, action_filename: str) -> Path:
    """Check if a plan already exists for this action file."""
    for plan_file in plans_folder.glob('*.md'):
        content = plan_file.read_text(encoding='utf-8')
        source_action = extract_metadata(content, 'source_action', '')
        if source_action == action_filename:
            return plan_file
    return None


def find_existing_approval(approval_folder: Path, action_filename: str) -> Path:
    """Check if an approval already exists for this action file."""
    for approval_file in approval_folder.glob('*.md'):
        content = approval_file.read_text(encoding='utf-8')
        source_action = extract_metadata(content, 'source_action', '')
        if source_action == action_filename:
            return approval_file
    return None


def extract_metadata(content: str, key: str, default: str = '') -> str:
    """Extract a value from YAML frontmatter."""
    for line in content.split('\n'):
        if line.startswith(f'{key}:'):
            return line.split(':', 1)[1].strip()
    return default


def needs_approval(content: str, filename: str) -> bool:
    """
    Determine if an action requires human approval.
    """
    keywords = ['payment', 'invoice', 'money', 'approve', 'bank', 'transfer', 'website', 'client']
    filename_lower = filename.lower()
    content_lower = content.lower()
    
    for keyword in keywords:
        if keyword in filename_lower or keyword in content_lower:
            return True
    
    return False


def create_plan_file(action_file: Path, original_file: str, plans: Path) -> Path:
    """Create a plan file in Plans folder."""
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    safe_name = original_file.replace(' ', '_').replace('-', '_').replace('.', '_')
    
    plan_content = f'''---
type: plan
created: {datetime.now().isoformat()}
source_action: {action_file.name}
original_file: {original_file}
status: in_progress
---

# 📋 Plan: Process {original_file}

## Objective
Process the action item following Company Handbook rules.

## Steps
- [x] Read and understand the action item
- [x] Create this plan
- [ ] Determine required actions
- [ ] Execute actions (or request approval if needed)
- [ ] Document actions taken below
- [ ] Move action file to Done when complete

## Actions Taken

*Document actions here as you complete them*

## Notes

*Add any relevant notes*

---
*Created by AI Employee Processor (Qwen - Bronze Tier)*
'''
    
    plan_filename = f'PLAN_{safe_name}_{timestamp}.md'
    plan_path = plans / plan_filename
    plan_path.write_text(plan_content, encoding='utf-8')
    
    return plan_path


def create_approval_file(action_file: Path, original_file: str, pending_approval: Path) -> Path:
    """Create an approval request file in Pending_Approval folder."""
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    safe_name = original_file.replace(' ', '_').replace('-', '_').replace('.', '_')
    
    approval_content = f'''---
type: approval_request
created: {datetime.now().isoformat()}
source_action: {action_file.name}
original_file: {original_file}
status: pending
action_required: review_and_approve
---

# ⚠️ Approval Required

## Request Details
- **Original File**: `{original_file}`
- **Action File**: `{action_file.name}`
- **Created**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

## Why Approval is Required
This item requires human review because it may involve:
- Financial transactions
- Website changes
- Client communications
- Other high-risk actions

## Instructions for Human Reviewer

### To Approve:
1. Review the action file: `Needs_Action/{action_file.name}`
2. Move this file to: `Approved/`
3. The AI will then process the action

### To Reject:
1. Move this file to: `Rejected/`
2. Add a note explaining why

## Related Files
- Action: `Needs_Action/{action_file.name}`
- Plan: (See Plans/ folder)

---
*Created by AI Employee (Bronze Tier) - Human-in-the-Loop*
'''
    
    approval_filename = f'APPROVAL_{safe_name}_{timestamp}.md'
    approval_path = pending_approval / approval_filename
    approval_path.write_text(approval_content, encoding='utf-8')
    
    return approval_path


# ============================================================================
# STEP 3: APPROVAL PROCESSOR - Moves Approved items to Done
# ============================================================================

def process_approved_items():
    """
    Process items that have been approved by moving them to Done.
    """
    approved = VAULT_PATH / 'Approved'
    done = VAULT_PATH / 'Done'
    needs_action = VAULT_PATH / 'Needs_Action'
    plans = VAULT_PATH / 'Plans'
    
    approval_files = list(approved.glob('*.md'))
    
    if not approval_files:
        return []
    
    log(f"Processing {len(approval_files)} approved item(s)", "✅")
    
    moved = []
    for approval_file in approval_files:
        content = approval_file.read_text(encoding='utf-8')
        source_action = extract_metadata(content, 'source_action', '')
        
        if source_action:
            # Move the original action file to Done
            action_file = needs_action / source_action
            if action_file.exists():
                shutil.move(str(action_file), str(done / action_file.name))
                moved.append(source_action)
                log(f"  Moved to Done: {action_file.name}", "📁")
            
            # Move the approval file to Done
            shutil.move(str(approval_file), str(done / approval_file.name))
            moved.append(approval_file.name)
    
    return moved


# ============================================================================
# UTILITY: Clean up duplicate files
# ============================================================================

def cleanup_duplicates():
    """Remove duplicate plan files, keeping only the latest for each action."""
    plans = VAULT_PATH / 'Plans'
    
    # Group plans by source action
    plans_by_action = {}
    for plan_file in plans.glob('*.md'):
        content = plan_file.read_text(encoding='utf-8')
        source_action = extract_metadata(content, 'source_action', '')
        if source_action:
            if source_action not in plans_by_action:
                plans_by_action[source_action] = []
            plans_by_action[source_action].append(plan_file)
    
    removed = 0
    for source_action, plan_files in plans_by_action.items():
        if len(plan_files) > 1:
            # Sort by creation time (newest first)
            plan_files.sort(key=lambda p: p.stat().st_mtime, reverse=True)
            # Keep the newest, remove others
            for old_plan in plan_files[1:]:
                old_plan.unlink()
                removed += 1
                log(f"  Removed duplicate: {old_plan.name}", "🗑️")
    
    return removed


# ============================================================================
# MAIN COMMANDS
# ============================================================================

def run_demo():
    """Run a complete demo showing the full flow."""
    print("\n" + "="*60)
    print("🤖 AI Employee - Bronze Tier Demo")
    print("="*60 + "\n")
    
    ensure_folders()
    
    # Clean up first
    log("Cleaning up duplicates...", "🧹")
    cleanup_duplicates()
    print()
    
    # Create a test file in Inbox
    inbox = VAULT_PATH / 'Inbox'
    test_file = inbox / f'demo_invoice_{datetime.now().strftime("%Y%m%d_%H%M%S")}.txt'
    test_content = """INVOICE #12345

Date: March 16, 2026
To: John Doe
From: ABC Company

Amount Due: $500.00
Payment Terms: Net 30

Please process payment at your earliest convenience.

Thank you for your business!
"""
    test_file.write_text(test_content, encoding='utf-8')
    log(f"Created test file in Inbox: {test_file.name}", "📄")
    time.sleep(1)
    
    # Watcher creates action file
    print("\n--- Step 1: Watcher Processing ---")
    action_files = check_inbox_for_new_files()
    if not action_files:
        log("No action files created", "⚠️")
        return
    print()
    
    # Processor creates Plan and Approval files
    print("--- Step 2: Qwen Processor ---")
    plans, approvals = process_needs_action_items()
    print()
    
    # Show results
    print("--- Step 3: Results ---")
    show_folder_status()
    print()
    
    # Simulate human approval
    if approvals:
        print("--- Step 4: Simulating Human Approval ---")
        for approval in approvals:
            pending = VAULT_PATH / 'Pending_Approval' / approval.name
            approved_folder = VAULT_PATH / 'Approved'
            if pending.exists():
                shutil.move(str(pending), str(approved_folder / approval.name))
                log(f"  Human approved: {approval.name}", "✍️")
        print()
        
        # Process approved items
        print("--- Step 5: Processing Approved Items ---")
        process_approved_items()
        print()
        
        # Show final status
        print("--- Final Status ---")
        show_folder_status()
    
    print("\n" + "="*60)
    print("✅ Demo Complete!")
    print("="*60)
    print()


def run_watcher():
    """Run the watcher continuously."""
    print("\n" + "="*60)
    print("👁️  AI Employee Watcher - Monitoring Inbox")
    print("="*60 + "\n")
    
    ensure_folders()
    
    log("Watcher started. Drop files into Inbox folder.")
    log("Press Ctrl+C to stop.\n")
    
    try:
        while True:
            action_files = check_inbox_for_new_files()
            if action_files:
                process_needs_action_items()
            time.sleep(3)
    except KeyboardInterrupt:
        log("Watcher stopped", "👋")


def run_processor():
    """Process all items in Needs_Action now."""
    print("\n" + "="*60)
    print("🤖 AI Employee Processor - Processing Needs_Action")
    print("="*60 + "\n")
    
    ensure_folders()
    
    # Clean up duplicates first
    log("Cleaning up duplicate plans...", "🧹")
    removed = cleanup_duplicates()
    log(f"Removed {removed} duplicate(s)", "🗑️")
    print()
    
    plans, approvals = process_needs_action_items()
    
    print()
    show_folder_status()


def run_full():
    """Run watcher + processor continuously."""
    print("\n" + "="*60)
    print("🤖 AI Employee - Full Mode (Watcher + Processor)")
    print("="*60 + "\n")
    
    ensure_folders()
    
    log("Full mode started. Drop files into Inbox folder.")
    log("Press Ctrl+C to stop.\n")
    
    try:
        while True:
            action_files = check_inbox_for_new_files()
            if action_files:
                process_needs_action_items()
            else:
                process_needs_action_items()
            process_approved_items()
            time.sleep(3)
    except KeyboardInterrupt:
        log("Full mode stopped", "👋")


def run_clean():
    """Clean up duplicate files."""
    print("\n" + "="*60)
    print("🧹 AI Employee - Cleaning Duplicates")
    print("="*60 + "\n")
    
    ensure_folders()
    
    removed = cleanup_duplicates()
    
    print()
    log(f"Removed {removed} duplicate file(s)", "✅")
    print()
    show_folder_status()


def show_folder_status():
    """Show the current status of all folders."""
    print("\n📊 Folder Status:")
    print("-" * 50)
    
    folders = {
        '📥 Inbox': 'Inbox',
        '⏳ Needs_Action': 'Needs_Action',
        '📋 Plans': 'Plans',
        '⚠️  Pending_Approval': 'Pending_Approval',
        '✅ Approved': 'Approved',
        '✅ Done': 'Done',
    }
    
    for label, folder in folders.items():
        folder_path = VAULT_PATH / folder
        if folder_path.exists():
            files = list(folder_path.glob('*.md'))
            print(f"  {label}: {len(files)} file(s)")
            for f in files[:5]:  # Show first 5 files
                print(f"    - {f.name}")
            if len(files) > 5:
                print(f"    ... and {len(files) - 5} more")
        else:
            print(f"  {label}: Folder not found")
    
    print()


# ============================================================================
# MAIN ENTRY POINT
# ============================================================================

def main():
    """Main entry point."""
    if len(sys.argv) < 2:
        command = 'status'
    else:
        command = sys.argv[1].lower()
    
    commands = {
        'demo': run_demo,
        'watch': run_watcher,
        'process': run_processor,
        'full': run_full,
        'status': show_folder_status,
        'clean': run_clean,
    }
    
    if command in commands:
        commands[command]()
    else:
        print(f"Unknown command: {command}")
        print("\nUsage: python run.py [demo|watch|process|full|status|clean]")
        print("\nCommands:")
        print("  demo    - Run complete demonstration")
        print("  watch   - Start file watcher (monitors Inbox)")
        print("  process - Process all items in Needs_Action")
        print("  full    - Run watcher + processor continuously")
        print("  status  - Show folder status")
        print("  clean   - Remove duplicate files")
        sys.exit(1)


if __name__ == '__main__':
    main()
