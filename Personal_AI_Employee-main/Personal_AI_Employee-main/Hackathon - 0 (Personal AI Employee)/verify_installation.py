# filepath: verify_installation.py
#!/usr/bin/env python3
"""
Verify Silver Tier Installation

Run this script to check if all required components are installed.
"""

import sys
import subprocess
from pathlib import Path

def check_python_package(name, import_name=None):
    """Check if a Python package is installed."""
    import_name = import_name or name
    try:
        __import__(import_name)
        print(f"  ✓ {name}")
        return True
    except ImportError:
        print(f"  ✗ {name} - NOT INSTALLED")
        return False

def check_node_package(name):
    """Check if a Node.js package is available."""
    try:
        result = subprocess.run(['node', '-e', f'require("{name}")'], 
                              capture_output=True, text=True, timeout=5)
        if result.returncode == 0:
            print(f"  ✓ {name}")
            return True
        else:
            print(f"  ✗ {name} - NOT INSTALLED")
            return False
    except Exception:
        print(f"  ✗ {name} - ERROR")
        return False

def check_file(path, description):
    """Check if a file exists."""
    if Path(path).exists():
        print(f"  ✓ {description}")
        return True
    else:
        print(f"  ✗ {description} - NOT FOUND")
        return False

def main():
    project_root = Path(__file__).parent
    vault_path = project_root / "AI_Employee_Vault"
    
    print("=" * 50)
    print("AI Employee - Silver Tier Installation Check")
    print("=" * 50)
    print()
    
    # Python packages
    print("Python Packages:")
    python_ok = all([
        check_python_package("playwright"),
        check_python_package("google-api-python-client", "googleapiclient"),
        check_python_package("google-auth-oauthlib", "google_auth_oauthlib"),
        check_python_package("watchdog"),
        check_python_package("requests")
    ])
    print()
    
    # Node.js
    print("Node.js:")
    try:
        result = subprocess.run(['node', '--version'], capture_output=True, text=True)
        print(f"  ✓ Node.js {result.stdout.strip()}")
        node_ok = True
    except Exception:
        print(f"  ✗ Node.js - NOT INSTALLED")
        node_ok = False
    print()
    
    # Files
    print("Project Files:")
    files_ok = all([
        check_file(vault_path / "scripts" / "orchestrator.py", "orchestrator.py"),
        check_file(project_root / "watchers" / "base_watcher.py", "base_watcher.py"),
        check_file(project_root / "watchers" / "filesystem_watcher.py", "filesystem_watcher.py"),
        check_file(project_root / "watchers" / "gmail_watcher.py", "gmail_watcher.py"),
        check_file(project_root / "watchers" / "whatsapp_watcher.py", "whatsapp_watcher.py"),
        check_file(project_root / "watchers" / "linkedin_watcher.py", "linkedin_watcher.py"),
        check_file(project_root / "mcp" / "email_mcp_server.js", "email_mcp_server.js"),
        check_file(vault_path / "Dashboard.md", "Dashboard.md"),
        check_file(vault_path / "Company_Handbook.md", "Company_Handbook.md")
    ])
    print()
    
    # Skills
    print("Skills:")
    skills_path = project_root / "skills"
    skills_ok = all([
        check_file(skills_path / "Create_Plan_Skill.md", "Create_Plan_Skill.md"),
        check_file(skills_path / "Send_Email_Skill.md", "Send_Email_Skill.md"),
        check_file(skills_path / "Post_LinkedIn_Skill.md", "Post_LinkedIn_Skill.md"),
        check_file(skills_path / "Handle_Approval_Skill.md", "Handle_Approval_Skill.md")
    ])
    print()
    
    # Vault folders
    print("Vault Folders:")
    folders_ok = all([
        check_file(vault_path / "Inbox", "Inbox/"),
        check_file(vault_path / "Needs_Action", "Needs_Action/"),
        check_file(vault_path / "Plans", "Plans/"),
        check_file(vault_path / "Pending_Approval", "Pending_Approval/"),
        check_file(vault_path / "Approved", "Approved/"),
        check_file(vault_path / "Done", "Done/"),
        check_file(vault_path / "Logs", "Logs/")
    ])
    print()
    
    # Summary
    print("=" * 50)
    if python_ok and node_ok and files_ok and skills_ok and folders_ok:
        print("✅ ALL CHECKS PASSED - Silver Tier Ready!")
        print()
        print("Next steps:")
        print("1. For Gmail: Place credentials.json in project root")
        print("2. For Email MCP: Set SMTP_USER and SMTP_PASS env vars")
        print("3. Run: python AI_Employee_Vault/scripts/orchestrator.py AI_Employee_Vault")
    else:
        print("❌ SOME CHECKS FAILED - Please install missing components")
        print()
        print("Run: setup.bat to install all dependencies")
    print("=" * 50)

if __name__ == "__main__":
    main()
