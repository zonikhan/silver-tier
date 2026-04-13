#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Comprehensive Verification Script for AI Employee - Bronze Tier

This script verifies that all required folders and files are properly set up
and functioning correctly.

Usage:
    python verify.py
"""

import sys
from pathlib import Path
from datetime import datetime


VAULT_PATH = Path(__file__).parent


def check_folder(folder_name: str, required: bool = True) -> tuple:
    """Check if a folder exists and count files."""
    folder = VAULT_PATH / folder_name
    exists = folder.exists() and folder.is_dir()
    file_count = len(list(folder.glob('*.md'))) if exists else 0
    return exists, file_count


def check_file(filename: str, required: bool = True) -> bool:
    """Check if a file exists."""
    file = VAULT_PATH / filename
    return file.exists() and file.is_file()


def verify_action_files_have_plans() -> list:
    """Verify each action file in Needs_Action has a corresponding plan."""
    needs_action = VAULT_PATH / 'Needs_Action'
    plans = VAULT_PATH / 'Plans'
    
    missing_plans = []
    
    for action_file in needs_action.glob('*.md'):
        content = action_file.read_text(encoding='utf-8')
        
        # Find if any plan references this action file
        has_plan = False
        for plan_file in plans.glob('*.md'):
            plan_content = plan_file.read_text(encoding='utf-8')
            if f'source_action: {action_file.name}' in plan_content:
                has_plan = True
                break
        
        if not has_plan:
            missing_plans.append(action_file.name)
    
    return missing_plans


def verify_action_files_have_approvals() -> tuple:
    """Verify which action files need approvals and have them."""
    needs_action = VAULT_PATH / 'Needs_Action'
    pending_approval = VAULT_PATH / 'Pending_Approval'
    
    keywords = ['payment', 'invoice', 'money', 'approve', 'bank', 'transfer', 'website', 'client']
    
    needs_approval = []
    has_approval = []
    missing_approval = []
    
    for action_file in needs_action.glob('*.md'):
        content = action_file.read_text(encoding='utf-8').lower()
        filename = action_file.name.lower()
        
        # Check if approval is needed
        requires_approval = any(kw in content or kw in filename for kw in keywords)
        
        if requires_approval:
            needs_approval.append(action_file.name)
            
            # Check if approval file exists
            approval_exists = False
            for approval_file in pending_approval.glob('*.md'):
                approval_content = approval_file.read_text(encoding='utf-8')
                if f'source_action: {action_file.name}' in approval_content:
                    approval_exists = True
                    has_approval.append(action_file.name)
                    break
            
            if not approval_exists:
                missing_approval.append(action_file.name)
    
    return needs_approval, has_approval, missing_approval


def verify_scripts_folder() -> list:
    """Verify scripts folder has all required files."""
    scripts = VAULT_PATH / 'scripts'
    required_files = [
        'orchestrator.py',
        'start.py',
        'stop.py',
        'utils.py',
    ]
    
    missing = []
    for file in required_files:
        if not (scripts / file).exists():
            missing.append(file)
    
    return missing


def verify_watchers_folder() -> list:
    """Verify watchers folder has all required files."""
    watchers = VAULT_PATH.parent / 'watchers'
    required_files = [
        'base_watcher.py',
        'filesystem_watcher.py',
    ]
    
    missing = []
    for file in required_files:
        if not (watchers / file).exists():
            missing.append(file)
    
    return missing


def main():
    """Run comprehensive verification."""
    print("\n" + "="*70)
    print("🔍 AI Employee - Bronze Tier Comprehensive Verification")
    print("="*70)
    print(f"Vault: {VAULT_PATH.absolute()}")
    print(f"Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("="*70 + "\n")
    
    all_passed = True
    
    # 1. Check required folders
    print("📁 FOLDER CHECK")
    print("-" * 70)
    required_folders = ['Inbox', 'Needs_Action', 'Plans', 'Pending_Approval', 'Approved', 'Rejected', 'Done', 'Logs']
    for folder in required_folders:
        exists, count = check_folder(folder)
        status = "✅" if exists else "❌"
        print(f"  {status} {folder}/: {'EXISTS' if exists else 'MISSING'} ({count} files)")
        if not exists:
            all_passed = False
    print()
    
    # 2. Check required files
    print("📄 REQUIRED FILES CHECK")
    print("-" * 70)
    required_files = ['Dashboard.md', 'Company_Handbook.md', 'Business_Goals.md', 'run.py', 'quick_test.py']
    for file in required_files:
        exists = check_file(file)
        status = "✅" if exists else "❌"
        print(f"  {status} {file}: {'EXISTS' if exists else 'MISSING'}")
        if not exists:
            all_passed = False
    print()
    
    # 3. Check scripts folder
    print("🔧 SCRIPTS FOLDER CHECK")
    print("-" * 70)
    missing_scripts = verify_scripts_folder()
    if missing_scripts:
        for script in missing_scripts:
            print(f"  ❌ scripts/{script}: MISSING")
            all_passed = False
    else:
        print("  ✅ All required scripts present")
    print()
    
    # 4. Check watchers folder
    print("👁️  WATCHERS FOLDER CHECK")
    print("-" * 70)
    missing_watchers = verify_watchers_folder()
    if missing_watchers:
        for watcher in missing_watchers:
            print(f"  ❌ watchers/{watcher}: MISSING")
            all_passed = False
    else:
        print("  ✅ All required watchers present")
    print()
    
    # 5. Verify action files have plans
    print("📋 ACTION → PLAN INTEGRITY CHECK")
    print("-" * 70)
    needs_action = VAULT_PATH / 'Needs_Action'
    action_count = len(list(needs_action.glob('*.md'))) if needs_action.exists() else 0
    print(f"  Action files in Needs_Action: {action_count}")
    
    missing_plans = verify_action_files_have_plans()
    if missing_plans:
        print(f"  ⚠️  {len(missing_plans)} action file(s) missing plans:")
        for f in missing_plans[:5]:
            print(f"     - {f}")
        all_passed = False
    else:
        print("  ✅ All action files have corresponding plans")
    print()
    
    # 6. Verify approval workflow
    print("⚠️  APPROVAL WORKFLOW CHECK")
    print("-" * 70)
    needs_approval, has_approval, missing_approval = verify_action_files_have_approvals()
    print(f"  Action files requiring approval: {len(needs_approval)}")
    print(f"  With approval files: {len(has_approval)}")
    
    if missing_approval:
        print(f"  ⚠️  {len(missing_approval)} approval file(s) missing:")
        for f in missing_approval[:5]:
            print(f"     - {f}")
        all_passed = False
    else:
        print("  ✅ All required approval files present")
    print()
    
    # 7. Summary
    print("="*70)
    print("📊 VERIFICATION SUMMARY")
    print("="*70)
    
    if all_passed:
        print("\n  ✅ ALL CHECKS PASSED!")
        print("  Bronze Tier is complete and properly configured.\n")
    else:
        print("\n  ❌ SOME CHECKS FAILED!")
        print("  Please review the issues above and fix them.\n")
        
        # Auto-fix suggestions
        print("="*70)
        print("🔧 AUTO-FIX SUGGESTIONS")
        print("="*70)
        
        if missing_plans or missing_approval:
            print("\n  To create missing plans and approvals, run:")
            print("  python run.py process\n")
        
        if missing_scripts or missing_watchers:
            print("  Some script files are missing. Check the scripts/ and watchers/ folders.\n")
    
    print("="*70 + "\n")
    
    return 0 if all_passed else 1


if __name__ == '__main__':
    sys.exit(main())
