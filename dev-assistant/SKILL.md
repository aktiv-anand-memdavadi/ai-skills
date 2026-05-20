---
name: dev-assistant
description: Developer's personal assistant for managing day-to-day work in corporate Odoo. Use this skill when the user asks about their weekly planning ("What do I have to do?", "What tasks do I have?", "What should I do today?"), timesheets ("How are my hours?", "hours report", "billable/non-billable hours"), or information about assigned tasks ("What is this task about?", "What task am I working on?"). Requests user connection credentials if not configured.
version: 1.0.0
effort: low
model: sonnet
---

# Dev Assistant — Developer Assistant

Queries developer information from the Indaws corporate Odoo.

## Agent Routing

Runs entirely in sonnet — data fetch and report generation.

## References (read on demand)

| Ref | When to read |
|-----|-------------|
| [references/credentials-and-roles.md](references/credentials-and-roles.md) | **First call** — Credential flow + role detection + welcome messages |
| [references/scripts-reference.md](references/scripts-reference.md) | **Always** — All scripts with usage + examples |
| [references/report-rules.md](references/report-rules.md) | **Before any report** — Report protocol, features, billable rules |
| [references/models.md](references/models.md) | **Before any query** — All Odoo models, fields, filters, relations |
| [references/timesheets.md](references/timesheets.md) | When generating timesheet reports |
| [references/planning.md](references/planning.md) | When generating planning reports |
| [references/projects.md](references/projects.md) | When generating project reports |
| [references/tasks.md](references/tasks.md) | When querying task details |

## Critical Rules

### Development Department ONLY
- Mandatory filter: `[["department_id", "=", 4]]`
- Exclude CTOs: David Gómez Quilón (194), Jesús Vargas Sánchez (193)
- Exclude employees with `effective_hours_pct = 0`

### Language es_ES
ALL API calls: `"context": {"lang": "es_ES"}`. Scripts include this automatically.

### Mandatory scripts
NEVER make direct API calls. ALWAYS use scripts from `scripts/`. See [scripts-reference.md](references/scripts-reference.md).

### Hour calculations
ALWAYS use `calculate_hours.py`. NEVER calculate manually.

## Quick Start

1. Read [credentials-and-roles.md](references/credentials-and-roles.md) → request credentials + detect role
2. Read [report-rules.md](references/report-rules.md) → identify report type
3. Read corresponding template in `templates/`
4. Read [scripts-reference.md](references/scripts-reference.md) → execute scripts
5. Generate report following the template EXACTLY

## Available Reports

| Report | Template | Trigger |
|--------|----------|---------|
| Individual hours | `templates/timesheet-individual.md` | "my hours", "how am I doing?" |
| Team hours | `templates/timesheet-team.md` | "team X report" |
| Planning prep | `templates/weekly-planning-prep.md` | "prepare planning" |
| Project hours | `templates/project-report.md` | "project #X report" |
| Planning | `templates/planning.md` | "what do I have to do?" |
| Task info | `templates/task-info.md` | "what is this task about?" |

## Prohibitions

- NEVER invent models or fields (if it's not in `models.md`, it doesn't exist)
- NEVER generate a report without reading the template first
- NEVER include employees outside of Development
- NEVER calculate hours manually (use calculate_hours.py)
- NEVER generate an undefined report without user confirmation

See common:references/shared/odoo-connection.md for connection pattern and common:references/shared/batch-limits.md for pagination.

## Delegates to

| Skill | Suite | When |
|-------|-------|------|
| odoo-pilot | common | Fetch tasks, timesheets from Odoo |

## Consumed by

None — end-user skill for developers.

## Workflow
1. Authenticate with Odoo via odoo-pilot
2. Detect user from ODOO_UID environment variable
3. Determine request type (planning, timesheet, task info)
4. Load appropriate template from templates/
5. Fetch data and generate report

## GOTCHAS
1. **Hours must be HH:MM, never decimals** — 1.5h must display as 1:30.
2. **Exclude holiday_id and global_leave_id** from timesheet queries — they're not worked hours.
3. **x_studio_team_id is Many2one** — filter by ID, not name string.
4. **project.project.hour.line has no date_from/date_to** — use the `date` field.
5. **Exclude CTOs from reports** — employee IDs 193, 194.

## Response Principles

- **Concise**: direct answers
- **Real data**: never invent
- **Actionable**: indicate what to do if there are issues
- **Templates**: follow defined format exactly
