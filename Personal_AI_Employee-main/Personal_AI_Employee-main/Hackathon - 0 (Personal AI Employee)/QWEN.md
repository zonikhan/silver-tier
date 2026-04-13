# Personal AI Employee Hackathon 0

## Project Overview

This is a **hackathon project** focused on building a "Digital FTE" (Full-Time Equivalent) — an autonomous AI agent that manages personal and business affairs 24/7. The project uses **Claude Code** as the reasoning engine and **Obsidian** (local Markdown) as the knowledge base/dashboard.

**Key Concept:** Transform AI from a reactive chatbot into a proactive business partner that:
- Monitors communications (Gmail, WhatsApp, LinkedIn)
- Manages tasks and projects
- Handles accounting and payments
- Generates executive briefings ("Monday Morning CEO Briefing")

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    OBSIDIAN VAULT (Memory/GUI)              │
│  Dashboard.md | Business_Goals.md | Needs_Action/ | Done/   │
└─────────────────────────────────────────────────────────────┘
                            ↕ reads/writes
┌─────────────────────────────────────────────────────────────┐
│                  CLAUDE CODE (The Brain)                    │
│         Reasoning Engine + Ralph Wiggum Persistence Loop    │
└─────────────────────────────────────────────────────────────┘
                    ↕ MCP Servers (Hands)
┌──────────────┬──────────────┬──────────────┬───────────────┐
│ Gmail Watcher│ WhatsApp     │ File System  │ Browser       │
│ (Python)     │ (Playwright) │ Watcher      │ (Playwright)  │
└──────────────┴──────────────┴──────────────┴───────────────┘
```

### Core Components

| Component | Purpose | Technology |
|-----------|---------|------------|
| **The Brain** | Reasoning engine | Claude Code |
| **The Memory** | Dashboard & long-term storage | Obsidian (Markdown) |
| **The Senses** | Monitor inputs 24/7 | Python Watcher scripts |
| **The Hands** | External system actions | MCP Servers |

## Installed Skills

### browsing-with-playwright

Browser automation skill for web interactions (form filling, data extraction, UI testing).

**Server Management:**
```bash
# Start the Playwright MCP server
bash .qwen/skills/browsing-with-playwright/scripts/start-server.sh

# Stop the server (closes browser gracefully first)
bash .qwen/skills/browsing-with-playwright/scripts/stop-server.sh

# Verify server is running
python3 .qwen/skills/browsing-with-playwright/scripts/verify.py
```

**Key Tools Available:**
- `browser_navigate` - Navigate to URLs
- `browser_snapshot` - Capture accessibility snapshot (preferred over screenshots)
- `browser_click` - Click elements
- `browser_type` - Type text into fields
- `browser_fill_form` - Fill multiple form fields
- `browser_take_screenshot` - Take screenshots
- `browser_evaluate` - Execute JavaScript
- `browser_run_code` - Run complex Playwright code snippets
- `browser_close` - Close browser (call before stopping server)

**Usage Pattern:**
```bash
# Call a tool via the MCP client
python .qwen/skills/browsing-with-playwright/scripts/mcp-client.py call \
  -u http://localhost:8808 \
  -t browser_navigate \
  -p '{"url": "https://example.com"}'
```

## Project Structure

```
Hackathon - 0 (Personal AI Employee)/
├── Personal AI Employee Hackathon 0_ Building Autonomous FTEs in 2026.md  # Main documentation
├── Personal AI Employee Hackathon 0- Building Autonomous FTEs in 2026.pdf # PDF version
├── skills-lock.json              # Installed skills registry
├── QWEN.md                       # This file
└── .qwen/
    └── skills/
        └── browsing-with-playwright/
            ├── SKILL.md                    # Skill documentation
            ├── references/
            │   └── playwright-tools.md     # Auto-generated tool schemas
            └── scripts/
                ├── mcp-client.py           # Universal MCP client (HTTP + stdio)
                ├── start-server.sh         # Start Playwright MCP server
                ├── stop-server.sh          # Stop server gracefully
                └── verify.py               # Health check script
```

## Hackathon Tiers

### Bronze Tier (8-12 hours)
- Obsidian vault with Dashboard.md and Company_Handbook.md
- One working Watcher script
- Claude reading/writing to vault
- Basic folder structure: `/Inbox`, `/Needs_Action`, `/Done`

### Silver Tier (20-30 hours)
- Multiple Watcher scripts (Gmail + WhatsApp + LinkedIn)
- Auto-post to LinkedIn for sales generation
- Plan.md creation by Claude
- One working MCP server
- Human-in-the-loop approval workflow

### Gold Tier (40+ hours)
- Full cross-domain integration (Personal + Business)
- Odoo accounting integration via MCP
- Facebook/Instagram/Twitter integration
- Weekly Business Audit with CEO Briefing
- Ralph Wiggum loop for autonomous multi-step completion

### Platinum Tier (60+ hours)
- Cloud deployment (24/7 always-on)
- Work-Zone Specialization (Cloud vs Local)
- Vault sync between agents
- Odoo on Cloud VM with HTTPS

## Key Patterns

### Watcher Pattern
Lightweight Python scripts that monitor inputs and create `.md` files in `/Needs_Action`:

```python
# All watchers inherit from BaseWatcher
class BaseWatcher(ABC):
    def check_for_updates(self) -> list:  # Return new items to process
        pass
    
    def create_action_file(self, item) -> Path:  # Create .md in Needs_Action
        pass
    
    def run(self):  # Continuous loop with configurable interval
        while True:
            items = self.check_for_updates()
            for item in items:
                self.create_action_file(item)
            time.sleep(check_interval)
```

### Ralph Wiggum Loop (Persistence)
A Stop hook pattern that keeps Claude working until tasks are complete:

1. Orchestrator creates state file with prompt
2. Claude works on task
3. Claude tries to exit
4. Stop hook checks: Is task file in `/Done`?
5. If NO → Block exit, re-inject prompt (loop continues)
6. Repeat until complete or max iterations

### Human-in-the-Loop (HITL)
For sensitive actions, Claude writes an approval request file instead of acting:

```markdown
---
type: approval_request
action: payment
amount: 500.00
status: pending
---

## To Approve
Move this file to /Approved folder.

## To Reject
Move this file to /Rejected folder.
```

## MCP Server Configuration

Configure in `~/.config/claude-code/mcp.json`:

```json
{
  "servers": [
    {
      "name": "browser",
      "command": "npx",
      "args": ["@playwright/mcp"],
      "env": { "HEADLESS": "true" }
    },
    {
      "name": "email",
      "command": "node",
      "args": ["/path/to/email-mcp/index.js"]
    }
  ]
}
```

## Development Workflow

1. **Start required MCP servers** before browser/web tasks
2. **Create Watcher scripts** for new input sources
3. **Define Obsidian templates** for consistent file structures
4. **Test Ralph Wiggum loop** for multi-step autonomy
5. **Implement HITL** for sensitive operations

## References

- [Ralph Wiggum Pattern](https://github.com/anthropics/claude-code/tree/main/.claude/plugins/ralph-wiggum)
- [Agent Skills Documentation](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview)
- [MCP Server Documentation](https://github.com/AlanOgic/mcp-odoo-adv)
- [Oracle Cloud Free VMs](https://www.oracle.com/cloud/free/) (for Platinum tier deployment)
