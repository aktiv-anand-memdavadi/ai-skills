---
name: indaws-data-import
description: Advanced skill for creating and managing mass data imports into Odoo using the indaws_data_import module. Use when the user needs to import large volumes of data from CSV, Excel, JSON, or external APIs; set up scheduled imports; create data collectors; configure SFTP connections; or implement complex data transformations. This skill covers template creation, field mapping, Python code integration, parsers, schedulers, and troubleshooting. For simple Odoo load method imports, use the 'odoo-importation' skill instead.
version: 1.0.0
allowed-tools: [Bash, Read, Write, Glob, Grep, AskUserQuestion, EnterPlanMode]
effort: medium
model: opus
---

# inDAWS Data Import Skill

**Module:** `indaws_data_import` (Odoo 14.0-19.0) -- Enterprise-grade mass data imports.

## Agent Routing

| Phase | Model | Why |
|-------|-------|-----|
| Analyze source data | sonnet | Parse CSV/Excel structure |
| Design import mapping | **opus** | Complex field mapping decisions |
| Generate code | **opus** | Python code stages |

## When to Use This Skill vs odoo-importation

| Use Case | This Skill | odoo-importation |
|----------|-----------|------------------|
| Simple CSV/Excel import | Overkill | Perfect |
| Transformations / Custom Python | Yes | No |
| External API / SFTP / Scheduled | Yes | No |
| Millions of records (chunks) | Yes | Slow |
| Complex matching rules | Yes | Basic only |

**RULE:** Any advanced feature -> this skill. Basic imports -> recommend `odoo-importation`.

## Module Dependencies

```python
'depends': ['indaws_base', 'queue_job']
# pip install pandas dateutil xlrd openpyxl
```

**CRITICAL:** Verify dependencies are installed before creating import templates.

## Reference Files

Read these on demand -- do NOT load all at once.

| Reference | When to Read |
|-----------|-------------|
| [architecture.md](references/architecture.md) | Models, data flow (Connection->Variable->Collector), streaming |
| [workflow.md](references/workflow.md) | Full 4-step workflow: gather info, select use case, execute, validate |
| [python-code-stages.md](references/python-code-stages.md) | 6 code stages, `cell_value` vs `value`, eval context variables |
| [python-code-context.md](references/python-code-context.md) | Full eval context details and examples |
| [match-system.md](references/match-system.md) | Deduplication: `match=True` + `match_line_ids` (both required) |
| [variables-functions.md](references/variables-functions.md) | Variables returning functions, reusable helpers |
| [xml-noupdate.md](references/xml-noupdate.md) | noupdate gotcha during development |
| [performance-settings.md](references/performance-settings.md) | chunksize, commit_every, defer_compute, context_code |
| [common-pitfalls.md](references/common-pitfalls.md) | Critical gotchas and how to avoid them |

## Use Case Guides

| # | Guide | Covers |
|---|-------|--------|
| 1 | [Simple CSV Import](use-cases/01-simple-csv-import.md) | Products/contacts from CSV, basic field mapping |
| 2 | Excel with Relations | Many2one/Many2many fields, relational syntax |
| 3 | Scheduled Import | Cron, automatic file import, email notifications |
| 4 | [API Data Collector](use-cases/04-api-data-collector.md) | REST API, OAuth, JSON transformation |
| 5 | SFTP Automated Import | SFTP connection, download, process, archive |
| 6 | Custom Parser | Pre-process files, fixed-width, normalization |
| 7 | Complex Transformations | Multi-stage Python, computed values, cross-record |
| 8 | Migration Project | Legacy system, multiple tables, external IDs |

## Quick Start

```python
# 1. Create template
template = env['indaws.import.template'].create({
    'name': 'Import Products from CSV',
    'model_id': env.ref('product.model_product_product').id,
    'file_type': 'csv',
    'csv_separator': ';',
    'header_row': 1,
})

# 2. Add field mappings
env['indaws.import.template.line'].create({
    'template_id': template.id,
    'names': 'Code',
    'field_id': env.ref('product.field_product_product__default_code').id,
    'sequence': 10,
})

# 3. Execute
import_record = env['indaws.import'].create({
    'template_id': template.id,
    'file': base64.b64encode(open('products.csv', 'rb').read()),
    'filename': 'products.csv',
})
import_record.action_import()
```

## Top Gotchas

1. **`cell_value` not `value`** -- field code reads `cell_value`, writes `value`. #1 bug source.
2. **Match needs BOTH** -- `match=True` on lines AND `match_line_ids` records. Without both, duplicates on every run.
3. **`match_field_ids` is computed** -- NEVER write to it in XML/Python. Use `match_line_ids`.
4. **noupdate="1"** -- XML changes won't apply on upgrade. Fix: `UPDATE ir_model_data SET noupdate = false WHERE module = 'your_module'`.
5. **Connection params** -- injected into variable's eval context, NOT collector's. Variable output goes to collector under `variable.name`.

See common:references/shared/odoo-connection.md for connection pattern and common:references/shared/batch-limits.md for pagination.

See common:references/shared/field-mapping-syntax.md for field types and command tuples.

## Delegates to

| Skill | Suite | When |
|-------|-------|------|
| odoo-pilot | common | API connection |
| odoo-importation | common | load() method patterns |

## Consumed by

| Skill | Suite | For what |
|-------|-------|----------|
| importation-data-assistant | consultant | Advanced import workflows |

## GOTCHAS
1. **Match system uses ir.model.fields** — if field doesn't exist in target, match silently fails.
2. **Python code stages run in safe_eval** — no imports, no file I/O, use provided env.
3. **noupdate=1 on XML records skips updates** — force write if data needs refreshing.
4. **Large CSV files must use batch mode** — >1000 rows without batching causes memory issues.
5. **Date formats vary by source** — always normalize to YYYY-MM-DD before import.

## Related Skills

- **odoo-pilot** (required): Test imports via API
- **odoo-importation** (alternative): Simple bulk imports via load method
- **odoo-code-auditor** (complementary): Audit Python code quality
- **indaws-data-export** (complementary): Export data from Odoo (counterpart)
