# filepath: skills/Send_Email_Skill.md
# Send Email Skill

> **Purpose**: Send emails via SMTP using the Email MCP Server with proper approval workflow.

---

## Overview

This skill enables the AI Employee to send professional emails through the Email MCP Server, following Company Handbook templates and approval rules.

---

## Prerequisites

### Environment Variables

```bash
export SMTP_HOST=smtp.gmail.com
export SMTP_PORT=587
export SMTP_USER=your-email@gmail.com
export SMTP_PASS=your-app-password
```

### MCP Server Running

```bash
node mcp/email_mcp_server.js
```

---

## When to Use

Trigger this skill when:
- Email response has been drafted
- Approval has been granted (if required)
- Item is in `/Approved` folder with `action_type: send_email`

---

## Approval Workflow

### Step 1: Create Approval Request

For emails requiring approval, create a file in `/Pending_Approval`:

```markdown
---
type: approval_request
action_type: send_email
to: client@example.com
subject: Re: Project Update
status: pending
---

# 📧 Email Approval Request

## Email Details
- **To**: client@example.com
- **Subject**: Re: Project Update

## Proposed Content
```text
Dear Client,
Thank you for your message.
[Main response content here]
Best regards,
AI Employee
```

## To Approve
Move this file to `/Approved` folder.

## To Reject
Move this file to `/Rejected` folder.
```

### Step 2: Wait for Human Approval

Human reviewer moves file from `/Pending_Approval` → `/Approved`

### Step 3: Execute Send

Orchestrator detects approved file and triggers email send via MCP.

---

## Email Templates

### Default Template
```
Subject: Re: {original_subject}

Dear {name},

Thank you for your message. {acknowledgment}

{main_response}

Best regards,
{sender_name}
```

### Professional Template
```
Subject: Re: {original_subject}

Dear {name},

I hope this email finds you well.

{main_response}

Best regards,
{sender_name}
```

---

## MCP Tool Usage

```json
{
  "jsonrpc": "2.0",
  "method": "tools/call",
  "params": {
    "name": "send_email",
    "arguments": {
      "to": "client@example.com",
      "subject": "Re: Project Update",
      "body": "Dear Client,\n\nThank you for your message...\n\nBest regards,\nAI Employee"
    }
  }
}
```

---

## Available MCP Tools

| Tool | Description |
|------|-------------|
| `send_email` | Send an email via SMTP |
| `list_templates` | List available email templates |
| `get_sent_emails` | Get list of recently sent emails |
| `test_connection` | Test SMTP connection |

---

## Related Files

- [[Company_Handbook]] - Rules of Engagement
- [[Handle_Approval_Skill]] - Approval workflow
- [[Create_Plan_Skill]] - Plan creation

---

*Skill Version: 0.2.0 (Silver Tier)*
