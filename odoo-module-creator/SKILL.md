---
name: odoo-module-creator
description: Use this skill when the user needs to create new Odoo modules (versions 14.0-19.0) following Indaws/Dynapps coding standards. Activates for module scaffolding, models, views, security, multi-company, and version-specific best practices. Supports plan mode for collaborative design.
version: 4.0.0
effort: medium
model: opus
allowed-tools: [Bash, Read, Write, Glob, Grep, AskUserQuestion, EnterPlanMode]
---

# Odoo Module Creator v4.0

Create Odoo modules (14.0-19.0) with Indaws/Dynapps standards, engine-aware patterns, and real subagent delegation.

## References (read BEFORE generating code)

| Ref | When |
|-----|------|
| `references/odoo-guidelines.md` | Always — naming, imports, structure, manifest |
| `references/multi-company.md` | Always — company_id, ir.rule, check_company |
| `references/workflow-details.md` | First use — full step-by-step with sub-items |
| `references/readme-changelog.md` | Always — README.rst and CHANGELOG.md templates |
| `references/qweb-reports/` | Only if PDF reports — anatomy, layout, CSS, widgets |
| `references/examples.md` | First time — 3 usage examples |
| Source code (symlinks) | Before inheriting → `base/{module}/models/*.py` |

See `common:references/shared/field-mapping-syntax.md` for field types and command tuples.

## Workflow

### STEP 0 — Gather requirements [STOP]

Pre-fill from `PROJECT_REGISTRY.md` if exists. Use `AskUserQuestion` for missing: version, tech name (`indaws_<area>_<feature>`), description, approach (A=plan ready / B=plan mode / C=scaffold), paths, multi-company (default YES → classify parent/child/shared). **Wait.**

### STEP 0.5 — Plan Mode (Option B only)

`EnterPlanMode` → search refs, Q&A, document architecture, exit with approval.

### STEP 1 — Analyze & Plan [STOP]

**NEVER** read version-api-reference or scan modules yourself. Always delegate to subagents.

**1a. Scan existing module [MANDATORY SUBAGENT]** (only if extending an existing module)

Launch a subagent:
- **model:** sonnet
- **description:** "scan module for inventory"
- **prompt:** "Invoke the skill 'odoo-module-scanner' on the module at {path}. Return JSON with keys: models, fields, views, security, controllers, js_components. Only scan and report — do NOT modify files."

Store result as `SCAN_RESULT`. Do NOT design architecture without it.

**1b. Load API reference [MANDATORY SUBAGENT]**

Launch a subagent:
- **model:** sonnet
- **description:** "load API ref for v{version}"
- **prompt:** "Invoke the skill 'odoo-version-api-reference'. For version {version}, return a summary of: field parameters, engine patterns (precompute, indexes), and gotchas relevant to module creation."

Store result as `API_RESULT`. Do NOT write code without it.

**1c. Design architecture [OPUS — this agent]**

Using `SCAN_RESULT` + `API_RESULT` + local references (odoo-guidelines, multi-company):
- Propose: structure, models+fields, views, security (ACL + ir.rules), deps
- Multi-company classification per model (parent/child/shared)
- Performance notes (precompute, indexes from API_RESULT)
- **Wait for user confirmation.**

### STEP 2 — Generate code [OPUS — this agent]

Generate in order: manifest → `__init__` → models (with engine patterns from API_RESULT) → security (ACL + ir.rules for every company_id model) → views → menus → data → reports (if needed) → README.rst → CHANGELOG.md.

### STEP 3 — Validate

**3a. Scan created module [MANDATORY SUBAGENT]**

Launch a subagent:
- **model:** sonnet
- **description:** "validate created module"
- **prompt:** "Invoke the skill 'odoo-module-scanner' on the module at {created_path}. Return JSON inventory. Check: all models in __init__.py, all company_id models have ir.rules, views use correct tag for version."

Store result as `VALIDATION_RESULT`. Review for completeness.

**3b. Quality gate [OPTIONAL SUBAGENT]** — suggest to user

Launch a subagent:
- **model:** sonnet
- **description:** "run quality gate"
- **prompt:** "Invoke the skill 'quality-gate' on the module at {created_path}. Run 5 gates. Return PASS/WARN/FAIL per gate."

**3c. Generate tests [OPTIONAL SUBAGENT]** — suggest to user

Launch a subagent:
- **model:** sonnet
- **description:** "generate tests"
- **prompt:** "Invoke the skill 'odoo-test-generator' on the module at {created_path}. Use SCAN inventory. Write test files."

Present summary to user.

## Delegates to

| Skill | Suite | When | Via |
|-------|-------|------|-----|
| odoo-module-scanner | common | Before extending + after creating | Subagent (mandatory) |
| odoo-version-api-reference | common | Before writing code | Subagent (mandatory) |
| quality-gate | common | After creating | Subagent (optional) |
| odoo-test-generator | developer | After creating | Subagent (optional) |

## Consumed by

| Skill | Suite | For what |
|-------|-------|----------|
| dev-assessment | developer | When assessment decides custom dev is needed |

## GOTCHAS

For version-specific gotchas, see API_RESULT from subagent 1b (53 entries in gotchas.md).

1. **Multi-company model without ir.rule** → data leaks
2. **M2O without check_company** → cross-company records visible
3. **Group rule without internal complement** → internal users lose access
4. **Computed store=True with incomplete depends** → never recalculates
5. **Deep depends path (depth>2)** → massive recomputation
6. **Monetary without currency_id before it** → write fails
7. **N+1 in compute loop** → query per record
8. **sudo() in compute** → bypasses all rules. Use compute_sudo=True
9. **Record rules AND vs OR** → wrong access logic
10. **No precompute on required+computed+store** → v19 NotNullViolation

### Ortografía es_ES obligatoria

Todo contenido en español DEBE usar acentos, eñes y diéresis (á, é, í, ó, ú, ñ, ü). NUNCA sin tildes.

## Absolute Prohibitions

- ❌ `cr.commit()` — transaction managed by framework
- ❌ Direct SQL if ORM exists — breaks access rules + cache
- ❌ `name_get()` in v18+ — use `_compute_display_name`
- ❌ `group_operator` in v17.2+ — use `aggregator`
- ❌ `@api.returns` in v19 — removed
- ❌ `record._cr/_context/_uid` — use `self.env.cr/context/uid`
