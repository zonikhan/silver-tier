#!/usr/bin/env python3
"""
Quick Test - Creates files in all folders for demonstration
"""

from pathlib import Path
from datetime import datetime
import shutil

VAULT = Path(__file__).parent

def main():
    print("\n" + "="*60)
    print("🧪 AI Employee - Quick File Generation Test")
    print("="*60 + "\n")
    
    # Ensure folders exist
    folders = ['Inbox', 'Needs_Action', 'Plans', 'Pending_Approval', 'Approved', 'Done', 'Logs']
    for f in folders:
        (VAULT / f).mkdir(parents=True, exist_ok=True)
    
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    
    # STEP 1: Create test file in Inbox
    print("Step 1: Creating test file in Inbox...")
    inbox_file = VAULT / 'Inbox' / f'client_request_{timestamp}.txt'
    inbox_file.write_text("""
Client Request - Website Update

From: client@example.com
Date: March 16, 2026

Hi,

Please update the homepage with the new product launch banner.
The banner assets are attached.

Thanks!
""")
    print(f"  ✓ Created: {inbox_file.name}")
    
    # STEP 2: Create action file in Needs_Action
    print("\nStep 2: Creating action file in Needs_Action...")
    action_file = VAULT / 'Needs_Action' / f'ACTION_client_request_{timestamp}.md'
    action_content = f'''---
type: file_drop
source: inbox
original_file: client_request_{timestamp}.txt
received: {datetime.now().isoformat()}
status: pending
priority: normal
---

# 📄 Action Required: Process client_request_{timestamp}.txt

## File Information
- **Original File**: `client_request_{timestamp}.txt`
- **Received**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

## Content
```
Client Request - Website Update

From: client@example.com
Date: March 16, 2026

Hi,

Please update the homepage with the new product launch banner.
The banner assets are attached.

Thanks!
```

## Required Actions
- [ ] Review the content above
- [ ] Determine what action is needed
- [ ] Create a plan in Plans/ folder
- [ ] Execute actions or request approval
- [ ] Move to Done when complete

---
*Created by AI Employee Watcher*
'''
    action_file.write_text(action_content, encoding='utf-8')
    print(f"  ✓ Created: {action_file.name}")
    
    # STEP 3: Create plan file in Plans
    print("\nStep 3: Creating plan file in Plans...")
    plan_file = VAULT / 'Plans' / f'PLAN_client_request_{timestamp}.md'
    plan_content = f'''---
type: plan
created: {datetime.now().isoformat()}
source_action: ACTION_client_request_{timestamp}.md
original_file: client_request_{timestamp}.txt
status: in_progress
---

# 📋 Plan: Process client_request_{timestamp}.txt

## Objective
Process the client request for website update.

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
*Created by AI Employee Processor (Qwen)*
'''
    plan_file.write_text(plan_content, encoding='utf-8')
    print(f"  ✓ Created: {plan_file.name}")
    
    # STEP 4: Create approval file in Pending_Approval
    print("\nStep 4: Creating approval file in Pending_Approval...")
    approval_file = VAULT / 'Pending_Approval' / f'APPROVAL_client_request_{timestamp}.md'
    approval_content = f'''---
type: approval_request
created: {datetime.now().isoformat()}
source_action: ACTION_client_request_{timestamp}.md
original_file: client_request_{timestamp}.txt
status: pending
action_required: review_before_website_changes
---

# ⚠️ Approval Required

## Request Details
- **Original File**: `client_request_{timestamp}.txt`
- **Action File**: `ACTION_client_request_{timestamp}.md`
- **Created**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

## Why Approval is Required
This item requires human review because it involves:
- Website changes (external-facing)
- Client request verification needed
- Potential business impact

## Instructions for Human Reviewer

### To Approve:
1. Review the action file: `Needs_Action/ACTION_client_request_{timestamp}.md`
2. Move this file to: `Approved/`
3. The AI will then process the action

### To Reject:
1. Move this file to: `Rejected/`
2. Add a note explaining why

---
*Created by AI Employee (Bronze Tier) - Human-in-the-Loop*
'''
    approval_file.write_text(approval_content, encoding='utf-8')
    print(f"  ✓ Created: {approval_file.name}")
    
    # STEP 5: Create a sample in Done folder
    print("\nStep 5: Creating completed example in Done...")
    done_action = VAULT / 'Done' / f'ACTION_completed_example_{timestamp}.md'
    done_content = f'''---
type: file_drop
source: inbox
original_file: completed_example.txt
received: {datetime.now().isoformat()}
status: completed
---

# 📄 Completed Example

This is an example of a completed action file.

## Original Content
```
Example task that was completed.
```

## Actions Taken
- [x] Reviewed the content
- [x] Determined action needed
- [x] Executed the action
- [x] Documented results
- [x] Moved to Done folder

---
*Completed by AI Employee*
'''
    done_action.write_text(done_content, encoding='utf-8')
    print(f"  ✓ Created: {done_action.name}")
    
    # Show final status
    print("\n" + "="*60)
    print("✅ Test Complete! Files created in all folders:")
    print("="*60)
    
    print("\n📁 Folder Contents:")
    print("-" * 50)
    
    for folder_name in ['Inbox', 'Needs_Action', 'Plans', 'Pending_Approval', 'Done']:
        folder = VAULT / folder_name
        files = list(folder.glob('*.md'))
        print(f"\n{folder_name}/:")
        if files:
            for f in files:
                print(f"  📄 {f.name}")
        else:
            print("  (empty)")
    
    print("\n" + "="*60)
    print("\n💡 To process items manually, run:")
    print(f"   cd {VAULT}")
    print("   python run.py process")
    print("\n💡 To start the watcher, run:")
    print("   python run.py watch")
    print("="*60 + "\n")


if __name__ == '__main__':
    main()
