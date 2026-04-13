# filepath: skills/Post_LinkedIn_Skill.md
# Post LinkedIn Skill

> **Purpose**: Automatically post updates to LinkedIn for sales generation and engagement.

---

## Overview

This skill enables the AI Employee to post updates to LinkedIn using Playwright browser automation, following approval workflow for content review.

---

## Prerequisites

### Playwright Installed

```bash
pip install playwright
playwright install
```

### Browser Automation Ready

```bash
# Start Playwright MCP server
bash .qwen/skills/browsing-with-playwright/scripts/start-server.sh
```

---

## When to Use

Trigger this skill when:
- Business update needs to be shared
- Sales generation post required
- Engagement content scheduled
- Response to LinkedIn message needed

---

## Approval Workflow

### Step 1: Create Approval Request

Create a file in `/Pending_Approval`:

```markdown
---
type: approval_request
action_type: post_linkedin
content_type: sales_update
status: pending
---

# 💼 LinkedIn Post Approval Request

## Post Content
```text
🚀 Exciting news! We're launching a new AI-powered service.

Key benefits:
✅ 24/7 autonomous operation
✅ Seamless integration

#AI #Automation #Business
```

## To Approve
Move this file to `/Approved` folder.

## To Reject
Move this file to `/Rejected` folder.
```

### Step 2: Wait for Human Approval

Human reviewer moves file from `/Pending_Approval` → `/Approved`

### Step 3: Execute Post

Orchestrator detects approved file and triggers LinkedIn post via Playwright.

---

## Post Types

### Sales Update
```
🚀 [Exciting announcement]
[Key benefits/features]
[Call to action]
[Relevant hashtags]
```

### Thought Leadership
```
💡 [Industry insight or tip]
[Explanation/value add]
[Question for engagement]
[Relevant hashtags]
```

### Company Update
```
📢 [Company news]
[Details]
[What it means for connections]
[Relevant hashtags]
```

---

## Playwright Automation Flow

1. **Navigate to LinkedIn** - `browser_navigate: https://www.linkedin.com`
2. **Click "Start a post"** - `browser_click: [data-testid="share-box-feed-entry"]`
3. **Type post content** - `browser_type: [contenteditable]`
4. **Click "Post"** - `browser_click: [aria-label="Post"]`
5. **Verify success** - `browser_snapshot: verify success message`

---

## Content Guidelines

| Element | Guideline |
|---------|-----------|
| Length | 100-300 characters optimal |
| Hashtags | 3-5 relevant tags |
| Emojis | 1-3 for visual appeal |
| Timing | Tue-Thu, 9-11 AM best |

---

## Related Files

- [[Company_Handbook]] - Rules of Engagement
- [[Handle_Approval_Skill]] - Approval workflow
- [[Send_Email_Skill]] - Email sending

---

*Skill Version: 0.2.0 (Silver Tier)*
