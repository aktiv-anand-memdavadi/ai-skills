---
name: odoo-module-upgrader
description: Comprehensive Odoo ERP upgrade assistant for migrating modules between Odoo versions (14-19). Handles XML views, Python API changes, JavaScript/OWL components, theme SCSS variables, and manifest updates. Use when user asks to upgrade Odoo modules, fix version compatibility issues, migrate themes between versions, or resolve Odoo 17/18/19 migration errors. Also handles post-database-upgrade module triage when invoked from odoo-database-upgrader FASE 3.5.
version: 1.0.0
effort: high
model: opus
---

# Odoo Module Upgrader

Migrates Odoo module source code between versions (14→19).

## Agent Routing

| Phase | Model | Why |
|-------|-------|-----|
| Scan module | sonnet | Delegate to odoo-module-scanner |
| Analyze migration path | **opus** | Version diff decisions |
| Apply migration patterns | **opus** | Code transformation |
| Validate | sonnet | Test compilation, imports |

## When to Read Which Reference

| Situation | Read |
|---|---|
| 16→17 migration (attrs, states, name_get) | `patterns/odoo16_to_17.md` |
| 17→18 migration (slug, reports, layout) | `patterns/odoo17_to_18.md` |
| 18→19 migration (RPC, kanban, groups) | `patterns/odoo18_to_19.md` |
| JavaScript/OWL v19 migration | `patterns/javascript_v19.md` |
| Common patterns (all versions) | `patterns/common_patterns.md` |
| QWeb PDF report migration | `fixes/qweb_report_fixes.md` |
| JavaScript batch fixes | `fixes/javascript_fixes.md` |
| XML automated fixes v19 | `fixes/xml_fixes.md` |
| XML automated fixes v16→v17 (attrs, states) | `fixes/xml_fixes_v16_v17.md` |
| XML automated fixes v17→v18 (t-raw, bootstrap) | `fixes/xml_fixes_v17_v18.md` |
| Post-upgrade triage (OCA/CUSTOM/INDAWS) | `reference/post_upgrade_triage.md` |
| Error diagnosis | `reference/error_catalog.md` |
| Full example | `examples/upgrade-example.md` |
| Version API diffs | `odoo-version-api-reference` skill |

## Workflow

### STEP 0: Context & Triage [STOP — ask user]

**0a. Gather info:**
- Module path(s) to upgrade
- Source version → target version
- If coming from `odoo-database-upgrader` FASE 3.5: read `logs/upgrade_credentials.json`
- **Pre-fill from registry:** Check if `desarrollos/PROJECT_REGISTRY.md` exists. If found, extract module classification (CE/EE/OCA/Indaws Core/Custom) — this pre-fills step 0b. Also read `desarrollos/PROJECT_REGISTRY_DEPS.md` for the dependency tree to determine migration order.

**0b. Classify modules** (CRITICAL — do this before writing any code):

If the registry provided classifications, use them as starting point. Otherwise query modules and classify:

Query modules in `to upgrade` / `to install` state and classify:

| Type | How to detect | Action |
|---|---|---|
| **CORE** | author contains "Odoo" | Already migrated by Upgrade Service — skip |
| **OCA** | author contains "OCA", "Tecnativa", "Akretion" | Install v18 code from OCA repo — do NOT migrate code |
| **INDAWS** | module name starts with `indaws_` | Delegate to `indaws-core-developer` skill |
| **CUSTOM** | everything else | Migrate code (this skill's main job) |
| **OBSOLETE** | no v18 port, no data worth keeping | Uninstall: `UPDATE ir_module_module SET state='uninstalled' WHERE name='...'` |

**0c. Present triage to user** and wait for confirmation per module.

**0d. For CUSTOM modules only**, **Scan module [SONNET SUBAGENT]:** Launch Agent(model: sonnet, description: "scan module") — invoke odoo-module-scanner on {path}. Output: models, fields, views, security, controllers, JS inventory. Present upgrade plan:
```
Module: <name> (<source> → <target>)
Files: <N> Python, <N> XML, <N> JS, <N> SCSS
Patterns to apply:
- [ ] attrs → expressions (16→17)
- [ ] name_get → _compute_display_name (16→17)
- [ ] ...
```

### STEP 1: Manifest Update
- Version: `"18.0.1.0.0"` format
- Add `'license': 'LGPL-3'` if missing
- Remove dead depends (`http_routing` absorbed in v18, etc.)
- Declare `external_dependencies`

### STEP 2: Apply Version-Specific Patterns
**Load API ref [SONNET SUBAGENT]:** Launch Agent(model: sonnet, description: "load API ref v{version}") — read odoo-version-api-reference v18-base/{topics} + diffs/v{version}-diff.md if != v18. Output: filtered API summary with version diffs. Read the appropriate `patterns/odooXX_to_YY.md` file(s) for the version jump.
For multi-version jumps (e.g. 16→18), apply patterns sequentially: 16→17 then 17→18.

### STEP 3: XML/View Transformations
Apply using patterns from the reference files. Key transforms by version:
- **16→17**: `attrs` → expressions, `states` → `invisible`, `tree` → `list`
- **17→18**: `t-raw` → `t-out`, Bootstrap class updates, report layout
- **18→19**: search `<group>` removal, `kanban-box` → `card`, `active_id` → `id`

### STEP 4: Python API Migrations
- **16→17**: `name_get` → `_compute_display_name`, `_name_search` signature
- **17→18**: `slug`/`unslug` relocation, report render API
- **18→19**: `@api.returns` removal, `groups_id` → `group_ids`, `url_for` move

### STEP 5: JavaScript/Frontend
- **16→17**: `@odoo-module` annotation mandatory
- **17→18**: Tour registration changes
- **18→19**: RPC service → fetch, `.include()` → `patch()`, `publicWidget` → `Interaction`

### STEP 6: Validate
```bash
docker compose run --rm odoo odoo-bin -u <module> --stop-after-init
```

### STEP 7: CHANGELOG
Update or create `CHANGELOG.md` with migration entry. See `examples/upgrade-example.md`.

## GOTCHAS

1. **OCA modules: install v18 from OCA repo** — do NOT migrate code. Only migrate if no v18 port exists.
2. **l10n_es moved to core in v18** — author "Spanish Localization Team" ships with CE/EE, not OCA.
3. **Studio models (x_*) lack access rules after upgrade** — add `ir.model.access` or AccessError.
4. **attrs conversion is NOT mechanical** — nested `'|'` domains need careful Python `or` conversion.
5. **Multi-version jumps are sequential** — 16→18 = apply 16→17 then 17→18. Never skip versions.
6. **http_routing absorbed in v18** — remove from depends, now in core `ir.http`.
7. **name_get works in v17** but deprecated — only refactor if actively maintaining.
8. **indaws_* modules** — delegate to `indaws-core-developer`, don't use generic patterns.
9. **product_pack, auditlog, server_action_mass_edit** — have v18 OCA ports, check before migrating.
10. **Deployment target matters** — odoo.sh vs indaws.cloud (`indaws/odoo-slim`). Test with correct image.
11. **Remove dead code BEFORE migrating** — less code = fewer errors. Use `odoo-module-scanner` first.
12. **Dropped fields stay in DB** — column persists in PostgreSQL. Use `pre-migrate.py` or leave it.
13. **Migration scripts** — consult `odoo-version-api-reference` → `migration-scripts-decision.md` + `migration-scripts-writing.md`.

## Scripts

| Script | Purpose |
|---|---|
| `scripts/upgrade_manifest.py` | Batch update manifests (version, license, deps) |
| `scripts/fix_rpc_service.py` | Automated RPC→fetch migration for JS files |

For shared ecosystem patterns, see common:references/shared/.

## Delegates to

| Skill | Suite | When |
|-------|-------|------|
| odoo-version-api-reference | common | Migration patterns per version |
| odoo-module-scanner | common | Inventory before migrating |

## Consumed by

| Skill | Suite | For what |
|-------|-------|----------|
| service-desk | consultant | Escalated bugs requiring migration |
| migration-assistant | common | Module migration phase |

