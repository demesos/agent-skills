# agent-skills

A collection of Agent Skills for Claude and other SKILL.md-compatible AI assistants.

Skills are modular instruction packages that Claude loads automatically when relevant,
giving it specialized knowledge for specific tasks. They follow the
[open Agent Skills standard](https://agentskills.io) (SKILL.md format) and work with
Claude Code, Claude.ai, OpenAI Codex CLI, and other compatible tools.

## Install all skills

```
npx skills add demesos/agent-skills
```

Or install a single skill manually: copy the folder from `skills/` into your
`~/.claude/skills/` directory (personal) or `.claude/skills/` (project-level).

---

## Skills

### python-tkicon

Add a custom pixel-art icon to any Python Tkinter application.

Covers the full workflow: suggesting a design concept based on your project,
generating a 16×16 draft using a retro palette, launching an in-chat pixel editor
for refinement, stripping PNG metadata to produce a minimal file, and integrating
the final icon as a base64 string directly into your Python code — no external
files required at runtime.

![Icon editor](pics/python-tkicon-screenshot.png)

**Triggers on:** "add an icon to my Tkinter app", "set the window icon",
"make my Python app look more professional"

---

### javascript-page

Handle JavaScript-rendered web pages (SPAs) and blocked domains in Claude's
network sandbox.

When `web_fetch` returns an empty shell, this skill provides ready-to-use
Playwright/headless Chrome patterns for page loading, search field interaction,
XHR API interception, and iframe handling. Also covers the full escalation path
when a domain is blocked (403 `host_not_allowed`): diagnosing via JWT inspection,
guiding the user to add domains in Claude Settings → Capabilities, and generating
a continuation prompt so work can resume seamlessly in a new session.

**Triggers on:** JS-rendered page, SPA, single-page app, Playwright, headless Chrome,
403 host_not_allowed, domain blocked, network sandbox, page content empty

---

### xquik-x-data

Build and review Xquik REST API, remote MCP, and webhook integrations for
X data workflows. The skill requires agents to source-check Xquik's public
docs, OpenAPI document, and MCP manifest before writing code or examples.

**Triggers on:** Xquik API, Xquik MCP, Xquik webhooks, Xquik X data,
source-backed Xquik integration

Xquik is an independent third-party service. Not affiliated with X Corp.
"Twitter" and "X" are trademarks of X Corp.

---

## Related tools

### Chronicle – Time Keeper for Claude.ai

A Tampermonkey userscript that tracks per-turn timing statistics for your Claude.ai
sessions. Understand how long Claude takes to generate responses, how much idle time
passes between your prompts, and how your usage patterns look over time.

Features a floating overlay with three views: live turn-by-turn stats for the current
session, a 14-day history with a bar chart, and a full session list with delete and
CSV export. Data is stored locally in your browser. Right-click the stopwatch button
for cleanup and export options.

![Chronicle](pics/chronicle-screenshot.png)

[Install from Greasy Fork](https://greasyfork.org/en/scripts/567390-chronicle-time-keeper-for-claude-ai)
— requires Tampermonkey, Greasemonkey, or Violentmonkey

---

## License

MIT — see [LICENSE](LICENSE)
