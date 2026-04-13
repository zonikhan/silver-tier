# filepath: skills/Create_Plan_Skill.md
# Create Plan Skill

> **Purpose**: Automatically create structured action plans for items in Needs_Action folder.

---

## Overview

This skill analyzes incoming items (emails, messages, files) and creates detailed Plan.md files that guide Claude Code through task completion using the Ralph Wiggum persistence pattern.

---

## When to Use

Trigger this skill when:
- New `.md` file appears in `/Needs_Action`
- Item has been categorized and prioritized
- Ready to begin autonomous processing

---

## Output Format

Creates a Plan.md file in `/Plans` folder:

```markdown
---
created: 2026-03-23T10:30:00
source: EMAIL_john_Project_Update_Request.md
status: in_progress
priority: P1
type: email
---

# 📋 Plan: EMAIL_john_Project_Update_Request.md

## Objective
Process the item and complete required actions.

## Required Actions
- [ ] Read and understand the email content
- [ ] Categorize by priority (P0-P4)
- [ ] Draft response if needed
- [ ] Move to /Done when complete

## Actions Taken
*Will be filled by Claude Code*

---
*Created by Create_Plan_Skill v0.2*
```

---

## Action Types by Item

### Email Items
- [ ] Read and understand the email content
- [ ] Categorize by priority (P0-P4 per Company Handbook)
- [ ] Draft response if needed
- [ ] Send response via Email MCP Server (if approved)
- [ ] Move item to /Done when complete

### WhatsApp Messages
- [ ] Read and understand the WhatsApp message
- [ ] Categorize by priority
- [ ] Draft response (WhatsApp style - concise)
- [ ] Move to /Done when complete

### LinkedIn Notifications
- [ ] Review the LinkedIn notification
- [ ] Determine if response/action is needed
- [ ] Move to /Done when complete

---

## Priority Rules

| Priority | Response Time | Auto-Action |
|----------|--------------|-------------|
| P0 | Immediate | Flag only |
| P1 | < 4 hours | Draft response |
| P2 | < 24 hours | Full auto |
| P3 | < 48 hours | Full auto |
| P4 | When possible | Archive/delete |

---

## Related Files

- [[Company_Handbook]] - Rules of Engagement
- [[Handle_Approval_Skill]] - Approval workflow
- [[Send_Email_Skill]] - Email sending

---

*Skill Version: 0.2.0 (Silver Tier)*
