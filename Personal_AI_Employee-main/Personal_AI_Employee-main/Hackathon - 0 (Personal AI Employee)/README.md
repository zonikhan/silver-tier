# AI Employee - Bronze Tier

> **Your Personal AI Employee - Foundation Layer**
> **Brain: Qwen** | **Local-First** | **Human-in-the-Loop**

A fully working automation system that monitors files, processes them, creates plans, and requests approvals. This is the Bronze Tier implementation of the Personal AI Employee Hackathon 0.

---

## ✅ Bronze Tier - COMPLETED

### Deliverables Checklist

| Requirement | Status | Location |
|-------------|--------|----------|
| Obsidian vault with Dashboard.md | ✅ | `AI_Employee_Vault/Dashboard.md` |
| Company_Handbook.md | ✅ | `AI_Employee_Vault/Company_Handbook.md` |
| Business_Goals.md | ✅ | `AI_Employee_Vault/Business_Goals.md` |
| One working Watcher script | ✅ | `run.py` (inbox → Needs_Action) |
| Claude/Qwen reading/writing to vault | ✅ | `run.py process` command |
| Basic folder structure | ✅ | All folders created |
| **Needs_Action folder** | ✅ | Files generated automatically |
| **Plans folder** | ✅ | Plans created by processor |
| **Pending_Approval folder** | ✅ | Approval requests generated |

---

## 📁 Project Structure

```
Hackathon - 0 (Personal AI Employee)/
├── AI_Employee_Vault/              # Your Obsidian vault
│   ├── run.py                      # MAIN SCRIPT - Full automation
│   ├── quick_test.py               # Quick file generation test
│   ├── Inbox/                      # Drop files here for processing
│   ├── Needs_Action/               # ⭐ Action items (auto-generated)
│   ├── Plans/                      # ⭐ AI plans (auto-generated)
│   ├── Pending_Approval/           # ⭐ Approval requests (auto-generated)
│   ├── Approved/                   # Human-approved actions
│   ├── Rejected/                   # Rejected actions
│   ├── Done/                       # Completed items
│   ├── Logs/                       # Activity logs
│   ├── Dashboard.md                # Real-time status
│   ├── Company_Handbook.md         # Rules of engagement
│   └── Business_Goals.md           # Your objectives
│
├── watchers/                       # Watcher modules (alternative)
│   ├── base_watcher.py
│   └── filesystem_watcher.py
│
├── requirements.txt                # Project dependencies
└── README.md                       # This file
```

---

## 🚀 Quick Start

### Step 1: Run the Demo

```bash
cd AI_Employee_Vault
python run.py demo
```

This will:
1. Create a test file in `Inbox/`
2. Generate action file in `Needs_Action/`
3. Create plan in `Plans/`
4. Create approval request in `Pending_Approval/`
5. Simulate approval and move to `Done/`

### Step 2: View Generated Files

```bash
# Check all folders
python run.py status
```

### Step 3: Process Your Own Files

1. **Drop a file** into `AI_Employee_Vault/Inbox/`
2. **Run the processor:**
   ```bash
   python run.py process
   ```
3. **Check the results:**
   - `Needs_Action/` - Action items created
   - `Plans/` - Plans for each item
   - `Pending_Approval/` - Items needing your approval

---

## 📋 Commands Reference

| Command | Description |
|---------|-------------|
| `python run.py demo` | Run complete demonstration |
| `python run.py watch` | Start continuous file watcher |
| `python run.py process` | Process all items in Needs_Action now |
| `python run.py full` | Run watcher + processor continuously |
| `python run.py status` | Show folder status |
| `python quick_test.py` | Quick test - creates files in all folders |

---

## 🔄 Complete Flow Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                    AI Employee Flow (Bronze Tier)               │
└─────────────────────────────────────────────────────────────────┘

1. 📥 DROP FILE IN Inbox/
         │
         ▼
2. 👁️  WATCHER detects file
         │
         ▼
3. 📄 Creates ACTION file in Needs_Action/
         │
         ▼
4. 🤖 QWEN PROCESSES Needs_Action/
         │
         ├──────► Creates PLAN in Plans/
         │
         ├──────► If approval needed → Creates APPROVAL in Pending_Approval/
         │
         ▼
5. ✍️  HUMAN reviews Pending_Approval/
         │
         ├──────► Move to Approved/ → AI processes → Done/
         │
         └──────► Move to Rejected/ → Discard
         │
         ▼
6. ✅ COMPLETED - Files in Done/
```

---

## 📊 Folder Purpose

| Folder | Purpose | Auto/Manual |
|--------|---------|-------------|
| `Inbox/` | Drop files here for processing | Manual |
| `Needs_Action/` | Action items waiting to be processed | Auto-generated |
| `Plans/` | AI-created plans for each action | Auto-generated |
| `Pending_Approval/` | Items requiring human approval | Auto-generated |
| `Approved/` | Human-approved actions | Manual |
| `Rejected/` | Rejected actions | Manual |
| `Done/` | Completed items | Auto-moved |

---

## 🧪 Testing the System

### Test 1: Run the Demo
```bash
cd AI_Employee_Vault
python run.py demo
```

### Test 2: Create Files in All Folders
```bash
python quick_test.py
```

### Test 3: Process Your Own File
1. Create a text file in `Inbox/`
2. Run: `python run.py process`
3. Check `Needs_Action/`, `Plans/`, and `Pending_Approval/`

---

## 📝 Example Generated Files

### Needs_Action File
```markdown
---
type: file_drop
source: inbox
original_file: my_document.txt
received: 2026-03-16T...
status: pending
---

# 📄 Action Required: Process my_document.txt

## Content
[File preview here]

## Required Actions
- [ ] Review the content above
- [ ] Create a plan
- [ ] Execute actions
- [ ] Move to Done
```

### Plans File
```markdown
---
type: plan
created: 2026-03-16T...
source_action: ACTION_my_document.md
status: in_progress
---

# 📋 Plan: Process my_document.txt

## Steps
- [x] Read and understand
- [x] Create this plan
- [ ] Execute actions
- [ ] Move to Done
```

### Pending_Approval File
```markdown
---
type: approval_request
created: 2026-03-16T...
status: pending
---

# ⚠️ Approval Required

## Why Approval is Required
This item requires human review.

## To Approve:
Move this file to: Approved/
```

---

## 🔧 Customization

### Change Approval Triggers

Edit `run.py` → `needs_approval()` function:

```python
def needs_approval(content: str, filename: str) -> bool:
    keywords = ['payment', 'invoice', 'approve', 'website', 'client']
    # Add your own keywords
```

### Adjust Check Interval

```bash
python run.py watch  # Default: 3 seconds
```

---

## 📖 Core Files Explained

### `run.py` - Main Automation Script

This is the brain of the AI Employee. It contains:

1. **Watcher** - Monitors Inbox for new files
2. **Processor** - Reads Needs_Action, creates Plans
3. **Approval Generator** - Creates Pending_Approval files
4. **Approval Processor** - Moves approved items to Done

### `quick_test.py` - Quick Test Script

Creates sample files in all folders for demonstration.

### `Dashboard.md` - Status Dashboard

Open in Obsidian to see real-time status.

### `Company_Handbook.md` - Rules

Defines how the AI should behave.

---

## 🎯 Next Steps (Silver Tier)

After mastering Bronze tier:

1. **Gmail Watcher** - Monitor email inbox
2. **WhatsApp Watcher** - Monitor messages
3. **MCP Server Integration** - Send emails automatically
4. **Scheduled Tasks** - Daily briefings via cron
5. **Ralph Wiggum Loop** - Persistent autonomous processing

---

## 🛠️ Troubleshooting

### No files appearing in Needs_Action?

1. Ensure file is in `Inbox/` folder
2. Run: `python run.py process`
3. Check `Logs/` folder for errors

### Approval files not created?

The system creates approval files for items containing keywords like:
- payment, invoice, money, approve, bank, website, client

Add more keywords in `run.py` → `needs_approval()` function.

### Want to process files continuously?

```bash
python run.py full
```

---

## 📄 License

Personal AI Employee Hackathon 0 - Bronze Tier Implementation

---

*Built with ❤️ for the Personal AI Employee Hackathon 0*
*Powered by Qwen - Local-First AI Employee*
