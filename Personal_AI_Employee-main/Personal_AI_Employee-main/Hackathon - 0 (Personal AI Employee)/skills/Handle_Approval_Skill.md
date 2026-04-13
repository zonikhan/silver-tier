# filepath: skills/Handle_Approval_Skill.md
# Handle Approval Skill

> **Purpose**: Manage human-in-the-loop (HITL) approval workflow for sensitive actions.

---

## Overview

This skill implements the Human-in-the-Loop (HITL) pattern, ensuring sensitive actions require explicit human approval before execution.

---

## When Approval is Required

| Scenario | Threshold | Action |
|----------|-----------|--------|
| Payments (existing) | < $50 | Flag for review |
| Payments (existing) | ≥ $50 | **Require approval** |
| Payments (new payee) | Any amount | **Require approval** |
| Email to new contacts | First contact | **Require approval** |
| LinkedIn posts | Sales/promotional | **Require approval** |
| File deletions | Any file | **Require approval** |

---

## Approval File Format

Create in `/Pending_Approval`:

```markdown
---
type: approval_request
action_type: send_email
to: client@example.com
subject: Re: Project Proposal
status: pending
priority: P1
created: 2026-03-23T10:30:00
---

# 📧 Approval Request: Send Email

## Summary
- **Action**: Send Email
- **To**: client@example.com
- **Subject**: Re: Project Proposal

## Proposed Content
```text
Dear Client,
Thank you for your interest.
[Detailed response]
Best regards,
AI Employee
```

## Risk Assessment
- **Financial Impact**: None
- **Relationship Impact**: High

## Recommended Action
✅ **Approve** - Standard client communication

---

## Instructions

### To Approve
Move this file to `/Approved` folder.

### To Reject
Move this file to `/Rejected` folder.

### To Request Changes
Edit this file with comments and move back to `/Pending_Approval`.
```

---

## Approval Workflow

```
┌─────────────────┐
│  Action Needed  │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ Requires        │──── No ────► Execute Directly
│ Approval?       │
└────────┬────────┘
         │
        Yes
         │
         ▼
┌─────────────────┐
│ Create Approval │
│ Request File    │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ Move to         │
│ Pending_Approval│
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  Wait for       │
│  Human Review   │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ Human Moves To: │
└────┬──────┬─────┘
     │      │
     ▼      ▼
┌─────────┐ ┌──────────┐
│ Approved│ │ Rejected │
└────┬────┘ └────┬─────┘
     │           │
     ▼           ▼
┌─────────┐ ┌──────────┐
│ Execute │ │ Log &    │
│ Action  │ │ Archive  │
└─────────┘ └──────────┘
```

---

## Status Transitions

| From | To | Trigger |
|------|-----|---------|
| Needs_Action | Pending_Approval | AI detects approval needed |
| Pending_Approval | Approved | Human approves |
| Pending_Approval | Rejected | Human rejects |
| Approved | Done | AI executes action |
| Rejected | Done | AI archives |

---

## Orchestrator Integration

### Detection Loop

```python
def _requires_approval(self, metadata: dict) -> bool:
    if metadata.get('requires_approval') == 'true':
        return True
    if metadata.get('priority') == 'P0':
        return True
    # Check for financial keywords
    content = metadata.get('body', '').lower()
    if any(kw in content for kw in ['payment', 'invoice', '$']):
        return True
    return False
```

### Approved Item Processing

```python
def _process_approved_item(self, item: Path):
    metadata = self._read_frontmatter(item)
    action_type = metadata.get('action_type')
    
    if action_type == 'send_email':
        self._execute_send_email(item, metadata)
    elif action_type == 'post_linkedin':
        self._execute_linkedin_post(item, metadata)
    
    # Move to Done
    item.rename(self.done / item.name)
```

---

## Logging

All approval actions are logged:

```json
{
  "timestamp": "2026-03-23T10:30:00",
  "action_type": "approval_request",
  "target": "APPROVAL_send_email_001.md",
  "result": "pending"
}
```

---

## Related Files

- [[Company_Handbook]] - Rules of Engagement
- [[Send_Email_Skill]] - Email sending
- [[Post_LinkedIn_Skill]] - LinkedIn posting
- [[Create_Plan_Skill]] - Plan creation

---

*Skill Version: 0.2.0 (Silver Tier)*
