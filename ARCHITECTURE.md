# Developer Skills — Federated Architecture

## Overview

The developer skills suite uses a **federated architecture**: skills that execute tasks (create, upgrade, audit, test) delegate knowledge to shared reference skills instead of duplicating it.

```
LAYER 1: Knowledge Providers
┌──────────────────────────────────────────────┐
│  odoo-version-api-reference                   │
│  v18-base/ (ORM, fields, http, tools, JS...) │
│  diffs/ (v15, v16, v17, v19)                 │
│  engine-patterns, gotchas, secure-coding      │
└──────────────────────┬───────────────────────┘
                       │
LAYER 2: Task Executors │  (consume knowledge from Layer 1)
┌──────────────────────┴───────────────────────┐
│ module-creator  module-upgrader  code-auditor │
│ test-generator  database-analyzer  scanner    │
│ carrier-creator  database-upgrader  ...       │
└──────────────────────┬───────────────────────┘
                       │
LAYER 3: Source Code    │  (accessed via project symlinks)
┌──────────────────────┴───────────────────────┐
│  base/ → Odoo CE source                      │
│  enterprise/ → Odoo EE source                │
│  indaws-core/ → Indaws modules               │
│  (configured by indaws-project-setup)         │
└──────────────────────────────────────────────┘
```

## Dependency Contract

### Provider: `odoo-version-api-reference`

This skill is the **single source of truth** for Odoo API knowledge. Other skills MUST NOT duplicate this content.

| Reference | Content | Consumers |
|-----------|---------|-----------|
| `v18-base/orm-models.md` | BaseModel methods (CRUD, search, navigation) | module-creator, test-generator, code-auditor |
| `v18-base/orm-fields-simple.md` + `orm-fields-relational.md` | Field types + all parameters | module-creator, code-auditor |
| `v18-base/orm-environment.md` | Environment, decorators, cache | module-creator, code-auditor |
| `v18-base/orm-domains.md` | Domain operators, helpers | module-creator, test-generator |
| `v18-base/http.md` | Controllers, routing, auth | carrier-creator, code-auditor |
| `v18-base/tools.md` | Utility functions | all |
| `v18-base/javascript-*.md` | OWL components, hooks, services, views/widgets (4 files) | module-creator, module-upgrader |
| `v18-base/exceptions.md` | Exception hierarchy | test-generator, code-auditor |
| `v18-base/base-models.md` | ir.*, res.*, mixins | module-creator, code-auditor |
| `diffs/v{version}-diff.md` | Version deltas from v18 | module-creator, module-upgrader, database-analyzer |
| `engine-patterns.md` | Performance patterns | module-creator, code-auditor |
| `gotchas.md` | 40 error patterns | all |
| `secure-coding-quick.md` | Security rules (compact) | module-creator, carrier-creator, server-action-creator |
| `secure-coding-blocking.md` + `secure-coding-warning.md` | Security rules (full examples) | code-auditor, quality-gate |

### Provider: Source code (via symlinks)

When `indaws-project-setup` has been run, skills can read actual Odoo source code:

| Symlink | Use case |
|---------|----------|
| `base/sale/models/sale_order.py` | Read model before inheriting |
| `base/stock/models/stock_move.py` | Understand field structure |
| `enterprise/helpdesk/models/...` | EE model reference |
| `indaws-core/indaws_sale/models/...` | Indaws module reference |

### Consumer rules

Each consuming skill:
1. **References** version-api-ref by skill name in its SKILL.md
2. **Does NOT copy** API knowledge into its own references
3. **Keeps only** its own workflow, templates, and domain-specific content
4. **Falls back gracefully** when references are unavailable (see Fallback)

## Reference Format

When a skill references another, use this table format in SKILL.md:

```markdown
## External References

| Source | File | When |
|--------|------|------|
| `odoo-version-api-reference` | `v18-base/orm-models.md` | Before generating model code |
| `odoo-version-api-reference` | `diffs/v{target}-diff.md` | When targeting non-v18 version |
| `odoo-version-api-reference` | `secure-coding-quick.md` | Before delivering any code |
| Source code (symlinks) | `base/{module}/models/*.py` | Before inheriting a model |
```

## Fallback Pattern

Not every environment has symlinks configured. Skills MUST degrade gracefully:

```markdown
### Pre-check: Source code access

Before reading inherited models:
1. Check if `base/` symlink exists in project root (or cwd)
2. If found → Read actual source files for exact field definitions
3. If not found → Use this skill's references only (less precise).
   Inform user: "For better accuracy, run `/indaws-project-setup`"
```

## What each skill KEEPS vs DELEGATES

| Skill | Keeps (own content) | Delegates to version-api-ref |
|-------|--------------------|-----------------------------|
| module-creator | Workflow, Indaws guidelines, examples, readme-changelog | API changes, field params, gotchas |
| module-upgrader | Workflow, transformation templates, SQL fixes | Version diffs, JS migration patterns |
| code-auditor | Workflow, report template, standard-features detection, false positives | Security rules, performance patterns, conventions |
| test-generator | Workflow, 21 test patterns, detection matrix, tour patterns | Version differences, API signatures |
| database-analyzer | Workflow, estimation matrix, migration strategies | Version impact summary (not full release notes) |
| module-scanner | Workflow, detection patterns, output format | — |
| carrier-creator | Workflow, API contracts, provider patterns | HTTP layer, security rules |
| database-upgrader | Workflow, upgrade API, SQL fixes, scripts | — |
| studio-migration | Workflow, Studio scripts, troubleshooting | — |
| dev-assessment | Workflow, decision matrix | — |
| dev-assistant | Workflow, scripts, templates | — |
| data-import/export | Workflow, code context, use cases | — |
| rebrander | Workflow | — |

## Maintenance

When Odoo releases a new version:
1. Update `version-api-ref/diffs/v{new}-diff.md` — ONE file
2. All consuming skills automatically get the new version knowledge
3. No need to update 5+ skills independently
