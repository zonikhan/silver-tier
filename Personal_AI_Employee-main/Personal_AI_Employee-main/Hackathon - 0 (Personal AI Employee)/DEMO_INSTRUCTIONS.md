# 🧪 SILVER TIER LIVE DEMO

> **Purpose**: Aapko practically dikhana ke Silver Tier kaise kaam karta hai
> **Time**: 5 minutes

---

## 📋 Demo Scenario

**Situation**: Ek naya email aaya hai client se - "Project Update Request"

**Expected Flow**:
1. Email aaya → Gmail Watcher detect karega
2. Needs_Action mein file create hoga
3. Orchestrator Plan.md banayega
4. Approval request create hoga (kyunki client email hai)
5. Aap approve karenge
6. Email reply bheja jayega
7. Task complete → Done folder

---

## 🚀 DEMO START - Step by Step

### Step 1: Test Email Create Karein

Inbox mein ek test email drop karte hain:

```bash
# Create a test email file
echo "Hi, I need a project update. Please send me the latest status." > AI_Employee_Vault\Inbox\test_email_from_client.txt
```

### Step 2: Filesystem Watcher Start Karein

```bash
# Start the watcher (detects files in Inbox)
python watchers\filesystem_watcher.py AI_Employee_Vault 5
```

**Ye karega**:
- Inbox mein nayi file detect karega
- Needs_Action mein action file banayega
- Log karega

### Step 3: Orchestrator Run Karein

```bash
# Start orchestrator (processes Needs_Action)
python AI_Employee_Vault\scripts\orchestrator.py AI_Employee_Vault
```

**Ye karega**:
- Needs_Action check karega
- Plan.md banayega
- Approval request banayega
- Dashboard update karega

### Step 4: Approval Den (ya Reject Karein)

```bash
# Check Pending_Approval folder
dir AI_Employee_Vault\Pending_Approval

# Move file to Approved (simulate human approval)
move AI_Employee_Vault\Pending_Approval\*.md AI_Employee_Vault\Approved\
```

### Step 5: Processing Complete Dekhein

```bash
# Check Done folder
dir AI_Employee_Vault\Done

# Check Logs
type AI_Employee_Vault\Logs\*.jsonl
```

### Step 6: Dashboard Update Check

```bash
# View Dashboard
type AI_Employee_Vault\Dashboard.md
```

---

## 🎯 REAL DEMO - Abhi Chalate Hain!

Neeche diye gaye commands run karte hain aur dekhte hain kya hota hai:

```bash
# 1. Create test email
echo Hi, I need a project update. Please send me the latest status. > AI_Employee_Vault\Inbox\client_request.txt

# 2. Run filesystem watcher (will create action file)
python watchers\filesystem_watcher.py AI_Employee_Vault 5

# 3. In another terminal, run orchestrator
python AI_Employee_Vault\scripts\orchestrator.py AI_Employee_Vault

# 4. Check what was created
dir AI_Employee_Vault\Needs_Action
dir AI_Employee_Vault\Plans
dir AI_Employee_Vault\Pending_Approval
```

---

## 📊 Expected Output

### After Step 1 (Test Email):
```
✅ Created: Inbox\client_request.txt
```

### After Step 2 (Watcher):
```
👁️  Filesystem Watcher started
   Inbox: D:\...\AI_Employee_Vault\Inbox
   Detected new file: client_request.txt
   ✓ client_request.txt → FILE_client_request_20260324_010000.md
```

### After Step 3 (Orchestrator):
```
📋 Found 1 item(s) to process
  Processing: FILE_client_request_20260324_010000.md
    ✓ Created plan: PLAN_FILE_client_request_20260324_010000.md
    ✓ Created Claude prompt
    ⏳ Moving to Pending_Approval (requires human review)
```

### After Step 4 (Approval):
```
✅ File moved to Approved/
```

### After Step 5 (Complete):
```
  Processing approved: FILE_client_request_20260324_010000.md
    📧 Sending email...
    ✓ Moved to Done
```

---

## 🔍 Verification Commands

```bash
# Check all folders
tree AI_Employee_Vault /F

# Check logs
type AI_Employee_Vault\Logs\*.jsonl

# Check created plans
dir AI_Employee_Vault\Plans

# Check approval files
dir AI_Employee_Vault\Pending_Approval
dir AI_Employee_Vault\Approved
dir AI_Employee_Vault\Done
```

---

## 💡 Key Points

1. **Watchers** = Sensory system (detect new emails, messages, files)
2. **Orchestrator** = Brain (creates plans, processes items, handles approvals)
3. **Approval Flow** = Human control (Pending_Approval → Approved → Done)
4. **MCP Servers** = Hands (send emails, post to LinkedIn)
5. **Skills** = Knowledge base (how to do each task)

---

## ✅ Silver Tier Working Proof

Agar aapko ye dikhai de:
- ✅ Needs_Action mein files create ho rahe hain
- ✅ Plans folder mein Plan.md ban rahe hain
- ✅ Pending_Approval mein approval requests aa rahe hain
- ✅ Logs folder mein activity log ho rahi hai
- ✅ Dashboard update ho raha hai

**To Silver Tier 100% kaam kar raha hai!**

---

*Ready for live demo? Next page par actual demo chalate hain!*
