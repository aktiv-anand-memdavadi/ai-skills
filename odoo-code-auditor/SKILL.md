---
name: odoo-code-auditor
description: Comprehensive Odoo code auditor for analyzing Python, JavaScript, XML, and other Odoo module files. Use when users need to audit Odoo code, evaluate client code quality, assess technical debt, identify security vulnerabilities, performance issues, or compliance with Odoo conventions. Triggers include requests like "audit this Odoo module", "analyze Odoo code in path X", "evaluate Odoo project code quality", or "assess code from another partner". The skill generates detailed reports at three technical levels (high/medium/low) explaining findings in language appropriate for the target audience - from technical developers to non-technical stakeholders.
version: 1.0.0
effort: medium
model: sonnet
---

# Odoo Code Auditor

Comprehensive code auditing skill for Odoo modules. Focuses on code migrability, quality assessment, identifying code duplication, security vulnerabilities, performance issues, and compliance with Odoo conventions.

## Agent Routing

Runs entirely in sonnet — rule-based analysis and report generation.

**IMPORTANT: Before reporting any finding, consult [references/gotchas.md](references/gotchas.md)** to avoid false positives. Common mistakes include: flagging safe `%s` SQL patterns as injection, reporting `sudo()` without context, inflating severity on small modules, and ignoring the module's Odoo version when flagging deprecated APIs.

## References

| File | Contents | Load when |
|------|----------|-----------|
| [references/gotchas.md](references/gotchas.md) | False positive avoidance rules | **Always** (before reporting findings) |
| [references/migrability-checklist.md](references/migrability-checklist.md) | Deprecated APIs, version patterns, migration scoring | User selects Migrability |
| [references/code-quality-checklist.md](references/code-quality-checklist.md) | Duplication, complexity, maintainability, docs, organization | User selects Code Quality |
| [references/security-patterns.md](references/security-patterns.md) | SQL injection, XSS, access control, dangerous patterns | User selects Security |
| [references/performance-patterns.md](references/performance-patterns.md) | N+1 queries, ORM misuse, computed fields, memory | User selects Performance |
| [references/odoo-conventions.md](references/odoo-conventions.md) | Module structure, naming, model attributes, view conventions | User selects Conventions |
| [references/standard-features.md](references/standard-features.md) | Core features reimplemented as custom code | User selects Standard Features |
| [references/report-generation.md](references/report-generation.md) | Report lengths, technical levels, structure, scoring, severity | When generating the report |
| [references/analysis-techniques.md](references/analysis-techniques.md) | Search tools, batch processing, context management, example workflow | Planning analysis approach |
| [assets/report_template.md](assets/report_template.md) | Markdown report template | When generating the report |

## Quick Start Workflow

### 1. Gather Information
Ask the user (skip anything found in `desarrollos/PROJECT_REGISTRY.md`):
- **Module path(s)** and **current Odoo version**
- **Target Odoo version** (optional)
- **Focus areas** (at least one): Migrability, Code Quality, Security, Performance, Conventions, Standard Features
- **Technical level**: High / Medium / Low
- **Report length**: Extensive / Standard / Summary

If no focus areas specified, recommend Migrability + Code Quality.

### 1.5 Component Discovery
**Scan module [SONNET SUBAGENT]:** Launch Agent(model: sonnet, description: "scan module") — invoke odoo-module-scanner on {path}. Output: models, fields, views, security, controllers, JS inventory.

### 2. Module Discovery
Run structure analyzer:
```bash
python3 scripts/analyze_structure.py <path> [--recursive]
```

### 2.5 Load Version API (if Migrability selected)
**Load API ref [SONNET SUBAGENT]:** Launch Agent(model: sonnet, description: "load API ref v{version}") — read odoo-version-api-reference v18-base/{topics} + diffs/v{version}-diff.md if != v18. Output: filtered API summary with deprecated patterns.

### 3. Analyze by Category
Perform ONLY the analysis for user-selected categories. For each, load the corresponding reference file:
- **Migrability** -> `references/migrability-checklist.md`
- **Code Quality** -> `references/code-quality-checklist.md`
- **Security** -> `references/security-patterns.md`
- **Performance** -> `references/performance-patterns.md`
- **Conventions** -> `references/odoo-conventions.md`
- **Standard Features** -> `references/standard-features.md`

### 4. Generate Report
Load `references/report-generation.md` for structure, scoring, severity levels, and adaptation rules. Use `assets/report_template.md` as the base template.

For shared ecosystem patterns, see common:references/shared/.

## Delegates to

| Skill | Suite | When |
|-------|-------|------|
| odoo-version-api-reference | common | Detect deprecated APIs |
| odoo-module-scanner | common | Component discovery for audit |

## Consumed by

| Skill | Suite | For what |
|-------|-------|----------|
| odoo-flow-tester | common | Audit code issues found during testing |
| quality-gate | common | Deep code quality gate |

## Related Skills
- **odoo-module-scanner**: Pre-audit component inventory
- **odoo-module-upgrader**: Apply fixes found during audit
- **odoo-database-analyzer**: Legacy code scanning for migration planning

## Prohibitions
- Do NOT analyze categories the user did not select
- Do NOT load all reference files at once -- load on demand per category
- Do NOT report findings without checking gotchas.md first
- Do NOT skip asking the user for preferences (path, version, focus, level, length)

## Gotchas
- `%s` in `cr.execute` is safe (psycopg2 parameter binding) -- do NOT flag as SQL injection
- `sudo()` is normal in many contexts (mail, cron, portal) -- assess intent before flagging
- Small modules (<500 LOC) should not be penalized on architecture scores
- Always check the module's Odoo version before flagging deprecated APIs -- what's deprecated in 17+ may be correct for 14.0

### Ortografia es_ES obligatoria

Todo contenido generado en espanol DEBE usar acentos, enes y dieresis correctos (a, e, i, o, u, n, u). NUNCA generar texto sin tildes.
