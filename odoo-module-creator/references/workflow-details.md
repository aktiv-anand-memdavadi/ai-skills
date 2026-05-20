# Workflow Details — Odoo Module Creator

## STEP 0: Information Gathering [STOP]

**Pre-fill from registry:** Before asking the user, check if `desarrollos/PROJECT_REGISTRY.md` exists in the project root. If it does, read it and extract:
- **Odoo version** → from frontmatter `odoo_version`
- **Installed modules** → to know available dependencies (no need to ask for paths if symlinks exist)
- **Dependency tree** → read `desarrollos/PROJECT_REGISTRY_DEPS.md` to understand what's already available before designing the new module

Skip asking for any info already available in the registry. Still ask for anything missing.

Use `AskUserQuestion` to collect remaining info. **NEVER proceed without ALL required info.**

**Required:**
1. Target Odoo Version (14.0-19.0) — _skip if in registry_
2. Module Technical Name (`indaws_<area>_<feature>` or `dynapps_<area>_<feature>`)
3. Functional Description (problem, features, users)
4. Architecture Approach:
   - A: "I have a clear plan" → gather models/fields/views/security
   - B: "Help me design" → STEP 0.5 Plan Mode
   - C: "Basic scaffold" → minimal structure

**Paths:**
5. Destination path
6. Odoo CE path (recommended: `/opt/odoo/{version}/addons`) — _skip if symlink `base/` exists_
7. Odoo EE path (if applicable) — _skip if symlink `enterprise/` exists_
8. Indaws Core path (recommended) — _skip if symlink `indaws-core/` exists_

**Multi-company (default: YES):**
If the user's prompt does NOT mention multi-company, **ask** whether the
module should be multi-company compatible (recommend YES).
If confirmed (or not explicitly excluded), classify each new model as
parent/child/shared and apply patterns from `references/multi-company.md`.

**STOP** — Wait for response.

### STEP 0.5: Plan Mode (if Option B)

Use `EnterPlanMode`:
1. Search reference paths for similar modules
2. Q&A: clarify requirements, propose approaches
3. Document: models, fields, views, security, dependencies
4. Exit with approved architecture → continue to STEP 1

## STEP 1: Analysis & Planning [STOP]

1. **Consult reference paths** — search inherited models, existing fields, patterns
2. **Read engine-patterns.md** from `/odoo-version-api-reference` — apply performance + security patterns to plan
3. **Check version** — consult `/odoo-version-api-reference` for API differences
4. **Propose plan:**
   - Version + destination confirmed
   - Directory structure
   - Models (new + extended) with field types
   - Views + menus
   - Security (ACL + record rules if needed)
   - Dependencies (verified against reference paths)
   - **Multi-company** (company_id per model: parent=default, child=related, shared=none; ir.rule per model; _check_company_auto on parents) — see `references/multi-company.md`
   - **Performance notes** (indexes, precompute, store decisions)
   - **Security notes** (check_company, field groups, record rules)

**STOP** — Wait for confirmation.

## STEP 2: Module Creation

After confirmation, generate files in order:

1. `__manifest__.py` (version format: `{odoo_version}.1.0.0`)
2. `__init__.py` (root + subdirectories)
3. `models/*.py` — following class structure order from `references/odoo-guidelines.md`
   - **Apply engine patterns:** precompute, indexes, check_company, compute_sudo — see `/odoo-version-api-reference` references/engine-patterns.md
4. `security/ir.model.access.csv`
5. `security/ir_rules.xml` — **ALWAYS** create multi-company rules for every model with `company_id` (see `references/multi-company.md`)
6. `security/*_groups.xml` (if needed)
7. `views/*_views.xml` (version-appropriate: `<list>` for v19, `<tree>` for v18-)
8. `views/*_menus.xml`
9. `data/*.xml` (if applicable)
10. `report/*.py` + `report/*.xml` (only if user requested PDF reports) — consult `references/qweb-reports/report-anatomy.md` for ir.actions.report structure, `references/qweb-reports/layout-patterns.md` for page layout, and `references/qweb-reports/css-print.md` for wkhtmltopdf-compatible CSS
11. `README.rst` — follow template from `references/readme-changelog.md`. Include all applicable sections (description, configuration, usage, credits). Write for functional users, not developers.
12. `CHANGELOG.md` — follow template from `references/readme-changelog.md`. Create initial entry with version from manifest, today's date, all features listed under `Added`, and the author.

## STEP 3: Validation & Next Steps

1. Validate: dependencies, security, version-specific APIs, naming
2. Present file summary
3. **Suggest next skills:**
   - `/odoo-test-generator` → Generate tests for the created module
   - `/quality-gate` → Validate code quality before merge
   - `/odoo-module-scanner` → Analyze existing module before inheriting
