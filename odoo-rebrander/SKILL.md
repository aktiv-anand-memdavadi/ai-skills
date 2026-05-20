---
name: odoo-rebrander
description: Use this skill when the user needs to refactor and migrate Odoo modules from Indaws branding to Dynapps branding. Activates for tasks involving module renaming, code refactoring (models, views, XML IDs, translations), data migration script creation, and ensuring referential integrity during brand transitions. Handles complete rebranding workflow from analysis to migration execution.
version: 1.0.0
allowed-tools: [Bash, Read, Write, Glob, Grep, Edit]
effort: medium
model: opus
---

# Odoo Rebrander Skill

Manages the complete rebranding process from Indaws to Dynapps: code refactoring, naming cleanup, and data migration script generation. Ensures referential integrity and smooth transition between brand identities.

## Agent Routing

| Phase | Model | Why |
|-------|-------|-----|
| Scan module components | sonnet | Delegate to scanner |
| Plan rename strategy | **opus** | XML ID, deps, translations |
| Execute rename | **opus** | Code transformation |
| Generate migration script | **opus** | Data migration |

## References (read on demand)

| Ref | When to read |
|-----|-------------|
| [references/workflow-steps.md](references/workflow-steps.md) | **Always** — Full 3-step workflow (analyze → refactor → migrate) |
| [references/naming-rules.md](references/naming-rules.md) | **Always** — Naming cleanup rules, DO/DON'T, validation checklist, examples |
| `claude-docs/odoo-rebrander/upgradelib.md` | Before writing migration scripts — upgrade-util library |
| `claude-docs/odoo-rebrander/click-odoo.md` | Before writing migration scripts — execution patterns |

## Project Context

- **Legacy:** `/dynapps/indaws-odoo-ce` and `/dynapps/indaws-odoo-ee`
- **Target:** `/dynapps/dynapps-odoo-ce` and `/dynapps/dynapps-odoo-ee`
- **Migration Scripts:** `/dynapps/upgrade/`
- **From:** Indaws Business Solutions → **To:** Dynapps

## Quick Start

1. Read [references/workflow-steps.md](references/workflow-steps.md)
2. STEP 1: **Scan module [SONNET SUBAGENT]:** Launch Agent(model: sonnet, description: "scan module") — invoke odoo-module-scanner on {path}. Output: models, fields, views, security, controllers, JS inventory. Analyze module + propose plan [STOP — wait for confirmation]
3. STEP 2: Copy + refactor code (apply [naming-rules.md](references/naming-rules.md))
4. STEP 3: Create migration scripts (read upgradelib.md + click-odoo.md first)

## Core Naming Rule

**ELIMINATE `indaws` from model names. DO NOT use `dynapps` in models unless strictly necessary.**
Use functional names: `indaws.stock.picking` → `stock.process.picking` (NOT `dynapps.stock.picking`)

## Prohibitions

- NEVER delete old modules before successful migration
- NEVER use direct SQL without checking table/column existence
- NEVER leave `indaws` references in refactored code
- NEVER skip referential integrity checks

## GOTCHAS
1. **XML IDs contain the module name** — renaming module means updating ALL xml_id references.
2. **ir.model.data records persist after rename** — must create migration script to update module field.
3. **Translation files (.po) contain module name in paths** — regenerate, don't find-replace.
4. **Security groups reference module name** — ir.model.access.csv and ir.rule XML IDs must be updated.
5. **Depends in __manifest__.py must use new names** — if dependent modules also rebranded.

For shared ecosystem patterns, see common:references/shared/.

## Delegates to

| Skill | Suite | When |
|-------|-------|------|
| odoo-module-scanner | common | Scan components before rebranding |
| dynapps-brand | common | Dynapps naming and branding rules |

## Consumed by

None — standalone rebranding skill.

## Related Skills

- **odoo-module-scanner** — Analyze components before rebranding
- **odoo-version-api-reference** — Version-specific patterns if also upgrading version
- **dynapps-brand** — Target brand tokens and naming conventions

Rebranding is not just search-and-replace. It's an opportunity to clean technical debt while maintaining data integrity.
