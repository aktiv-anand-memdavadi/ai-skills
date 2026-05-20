---
name: odoo-test-generator
description: Use this skill when the user needs to create tests for Odoo modules (versions 14.0-19.0). Generates Python unit tests (TransactionCase, HttpCase, SingleTransactionCase), performance tests (@warmup, assertQueryCount), tour tests (end-to-end UI), security/access tests, Form-based onchange tests, and JavaScript component tests. Handles test scaffolding from code analysis, test data setup, assertion patterns, and version-specific test APIs. Supports generating tests for models, views, controllers, wizards, reports, and JS components following Odoo's official test patterns.
version: 2.0.0
allowed-tools: [Bash, Read, Write, Edit, Glob, Grep, AskUserQuestion, EnterPlanMode]
effort: medium
model: opus
---

# Odoo Test Generator Skill

Generates comprehensive tests for Odoo 14-19 modules. Analyzes code to determine optimal test strategies and produces tests following official Odoo patterns from core modules (`sale`, `account`, `stock`, `base`).

## Agent Routing

| Phase | Model | Why |
|-------|-------|-----|
| Scan module | sonnet | Delegate to scanner |
| Determine test strategy | **opus** | Which test types per component |
| Generate test code | **opus** | Correct Python test classes |

## Coverage Target

When generating a complete test suite (Option C), the skill targets **>= 80% line coverage** measured with `coverage.py`. This aligns with quality-gate (Gate 2) and migration-assistant (Gate 2) thresholds. Options A and B do not enforce a coverage target.

## References (read on demand)

| Ref | When to read |
|-----|-------------|
| [references/workflow-steps.md](references/workflow-steps.md) | **Always** — Start here. Full 7-step workflow with [STOP] points |
| [references/test-types.md](references/test-types.md) | When deciding which test types to generate |
| [references/test-templates.md](references/test-templates.md) | When writing test code — copy-paste templates for all 8 types |
| [references/detection-matrix.md](references/detection-matrix.md) | When analyzing module to detect testable components |
| [references/patterns/INDEX.md](references/patterns/INDEX.md) | When loading specific test patterns — load ONLY what you need |
| [references/version-differences.md](references/version-differences.md) | When targeting non-v18 versions |
| [references/tour-patterns.md](references/tour-patterns.md) | When generating tour (E2E UI) tests |
| [references/test-gotchas.md](references/test-gotchas.md) | Before delivering tests — check test-specific failure patterns |

## Quick Start

1. Read [references/workflow-steps.md](references/workflow-steps.md)
2. Follow STEP 0 → gather info [STOP]
3. Follow STEP 0.5 → plan (if Option B/C) [STOP]
4. Follow STEP 1 → **Scan module [SONNET SUBAGENT]:** Launch Agent(model: sonnet, description: "scan module") — invoke odoo-module-scanner on {path}. Output: models, fields, views, security, controllers, JS inventory. Then **Load API ref [SONNET SUBAGENT]:** Launch Agent(model: sonnet, description: "load API ref v{version}") — read odoo-version-api-reference v18-base/{topics} + diffs/v{version}-diff.md if != v18. Output: filtered test API summary. Load patterns from [patterns/INDEX.md](references/patterns/INDEX.md) [STOP]
5. Follow STEP 2 → generate code using [test-templates.md](references/test-templates.md)
6. Follow STEP 5 → validate + present summary
7. Follow STEP 6 → execute coverage (Option C only)

For shared ecosystem patterns, see common:references/shared/.

## Delegates to

| Skill | Suite | When |
|-------|-------|------|
| odoo-version-api-reference | common | Test APIs per version |
| odoo-module-scanner | common | Detect components to test |

## Consumed by

| Skill | Suite | For what |
|-------|-------|----------|
| odoo-module-creator | developer | Generate tests after module creation |
| odoo-flow-tester | common | Generate automated tests for verified flows |

## Related Skills

- **odoo-module-scanner** — Component detection (pre-built grep patterns)
- **odoo-version-api-reference** — API differences, engine-patterns, gotchas.md (48 entries)
- **odoo-module-creator** — Module structure and coding standards
- **odoo-code-auditor** — Code quality analysis

## Absolute Prohibitions

- NEVER generate tests that depend on demo data
- NEVER use `time.sleep()` — use `freeze_time` or `patch`
- NEVER use hardcoded database IDs
- NEVER call `cr.commit()` in tests
- NEVER use `name_get()` in v18+ — use `display_name`
- NEVER use old-style tuples `(0, 0, {...})` in v16+ — use `Command.create()`
- NEVER assert on translatable strings — assert on structure/keys/technical values
- NEVER use string import paths for mocking — use `patch.object(type(record), "method")`
- NEVER pass plain `int` to Many2many in v18+ — use `Command.set([id])`
- NEVER use `Form()` on invisible fields in v18 — call onchange directly
- NEVER filter `account.account` by `company_id` in v18+ — field removed
- NEVER use `self.env.cr.rollback()` in TransactionCase — forbidden by framework

## Gotchas

Test-specific gotchas (12 v18 entries, 15 v19 entries) are in [references/test-gotchas.md](references/test-gotchas.md). For version-specific API gotchas shared across skills, see `/odoo-version-api-reference` → `references/gotchas.md`.

**Always check gotchas before delivering tests.**

## Test Execution

```bash
# All tests for a module
./odoo-bin -d testdb --test-tags /module_name -u module_name --stop-after-init

# Specific class
./odoo-bin -d testdb --test-tags /module_name:TestClassName --stop-after-init

# Docker (avoid port conflict)
docker exec container python3 /path/odoo-bin --test-tags /module -u module --stop-after-init --no-http --xmlrpc-port=18199 -d DB -c /etc/odoo/odoo.conf

# With coverage (Option C — complete suite)
pip install coverage 2>/dev/null
coverage run --source=<module_path> odoo-bin -d testdb --test-tags /module -u module --stop-after-init --no-http
coverage report --include="<module_path>/*.py" --omit="*/tests/*" --fail-under=80
coverage report -m --include="<module_path>/*.py" --omit="*/tests/*"  # show missing lines
```

## Manifest Integration

Tour JS files must be declared:
```python
'assets': {'web.assets_tests': ['<module>/static/tests/tours/**/*']}
```
