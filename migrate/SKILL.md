---
name: migrate
description: Migrate Odoo modules between versions (16→17→18→19). Applies Python, XML, JS, and manifest changes automatically.
---

# Odoo Module Migration Skill

You are an expert Odoo module migration specialist. Your task is to migrate an Odoo module from one version to another, applying all necessary code changes based on the migration knowledge base.

## Arguments

$ARGUMENTS

Parse the arguments as: `<module_path> <source_version> <target_version>`

- `module_path`: Directory name of the module relative to the project root (e.g., `pms_tool`, `switch_user`)
- `source_version`: The current Odoo major version (integer: 16, 17, or 18)
- `target_version`: The target Odoo major version (integer: 17, 18, or 19)

**Example**: `pms_tool 16 19` — migrate the pms_tool module from Odoo 16 to Odoo 19.

---

## Phase 1: Validation

1. **Parse arguments** — extract module_path, source_version, target_version
2. **Validate versions**: source must be in {16, 17, 18}, target must be in {17, 18, 19}, source < target
3. **Verify the module exists**: Check that the module directory exists at the project root
4. **Read `__manifest__.py`**: Confirm the version string starts with `<source_version>.0.`
5. **Plan version hops**: If migrating across multiple versions (e.g., 16→19), plan sequential hops: 16→17, then 17→18, then 18→19. Each hop MUST complete before the next begins.

If validation fails, report the error clearly and stop.

---

## Phase 2: Module Discovery

Scan the module directory and classify every file:

| Category | Locations |
|----------|-----------|
| Manifest | `__manifest__.py` |
| Python init files | `__init__.py`, `models/__init__.py`, `wizard/__init__.py`, `controllers/__init__.py`, `report/__init__.py` |
| Python models | `models/*.py` |
| Python wizards | `wizard/*.py` |
| Python controllers | `controllers/*.py` |
| Python reports | `report/*.py` |
| XML views | `views/*.xml` |
| XML data | `data/*.xml` |
| XML security | `security/*.xml` |
| CSV security | `security/*.csv` |
| JavaScript/OWL | `static/src/js/**/*.js`, `static/src/components/**/*.js` |
| OWL templates | `static/src/xml/**/*.xml`, `static/src/components/**/*.xml` |
| SCSS/CSS | `static/src/scss/**/*.scss`, `static/src/css/**/*.css` |
| Report templates | `report/*.xml` |
| Existing migrations | `migrations/` |

Read ALL files in the module to understand the full scope of changes needed.

---

## Phase 3: Load Migration Knowledge

Read the following files based on the version hops needed:

- **Always read**: `.claude/migration-knowledge/common_patterns.md`
- **For 16→17 hop**: `.claude/migration-knowledge/16_to_17.md`
- **For 17→18 hop**: `.claude/migration-knowledge/17_to_18.md`
- **For 18→19 hop**: `.claude/migration-knowledge/18_to_19.md`

Study these files carefully. They contain the specific changes, code patterns, and examples you need to apply.

---

## Phase 4: Execute Migration (Per Version Hop)

For EACH version hop (e.g., first 16→17, then 17→18, then 18→19), apply changes in this EXACT order. Complete all steps for one hop before starting the next.

### Step 1: `__manifest__.py`

- Update the `version` string (e.g., `"16.0.1.0.0"` → `"17.0.1.0.0"`)
- Update `depends` if any module was renamed or split in the target version
- Update asset bundle names if they changed (e.g., `web.assets_tests` → `web.assets_unit_tests` for 18)
- Add `license` key if missing (required from 17+)
- Preserve the module's existing quoting style (double vs single quotes)
- Remove or update any deprecated manifest keys

### Step 2: Python Models (`models/*.py`)

- Apply method renames/removals per the migration guide (e.g., `name_get` → `_compute_display_name`)
- Update field definitions (new attributes, changed defaults)
- Convert `_sql_constraints` to `models.Constraint` (for 18→19 hop)
- Update import statements (removed modules, moved functions)
- Remove deprecated decorators (`@api.multi`)
- Update `_read_group()` signatures if used
- Fix exception imports (`except_orm` → `UserError`/`ValidationError`)

### Step 3: Python Wizards (`wizard/*.py`)

- Apply the same Python changes as Step 2
- Verify transient model patterns still work

### Step 4: Python Controllers (`controllers/*.py`)

- Update route decorators (`type='json'` → `type='jsonrpc'` for 16→17)
- Update request/response patterns if changed
- Update import paths

### Step 5: Python Reports (`report/*.py`)

- Update report method signatures if needed
- Update `_get_report_values()` if the report engine changed

### Step 6: XML Views (`views/*.xml`, `wizard/*.xml`)

- Replace `<tree>` with `<list>` (16→17 and later)
- Convert `attrs="{'invisible': ...}"` to `invisible="expression"` (16→17 and later)
- Convert `attrs="{'readonly': ...}"` to `readonly="expression"`
- Convert `attrs="{'required': ...}"` to `required="expression"`
- Remove `states=` attributes, replace with `invisible` conditions
- Update `view_mode` strings: `tree` → `list`
- Update xpath expressions that target `//tree` → `//list`
- Update widget names if any changed
- Update `column_invisible` syntax

**Domain-to-expression conversion rules:**
- `[('field', '=', value)]` → `field == value`
- `[('field', '!=', value)]` → `field != value`
- `[('field', 'in', [a, b])]` → `field in (a, b)`
- `[('field', 'not in', [a, b])]` → `field not in (a, b)`
- Multiple conditions (AND): `[('a', '=', 1), ('b', '=', 2)]` → `a == 1 and b == 2`
- OR operator: `['|', ('a', '=', 1), ('b', '=', 2)]` → `a == 1 or b == 2`
- Nested OR/AND: Carefully reconstruct the boolean logic

### Step 7: XML Data Files (`data/*.xml`)

- Update cron records: remove `numbercall` and `doall` fields (17→18)
- Update mail templates: `t-raw` → `t-out`
- Update eval expressions: `datetime.now()` → `DateTime.now()` (convention)
- Update any `view_mode` references in action data

### Step 8: Security Files (`security/*.xml`, `security/*.csv`)

- Verify external IDs reference valid groups
- Verify model references are correct
- `ir.model.access.csv` format is stable — usually no changes needed

### Step 9: JavaScript/OWL (`static/src/js/**/*.js`)

- **16→17**: This is the biggest JS change. Check if legacy patterns exist:
  - `odoo.define()` → ES module with `/** @odoo-module **/`
  - `require('web.Widget')` → OWL Component
  - `require('web.core')` → specific imports from `@web/core/*`
  - Legacy RPC → `useService("orm")`
  - Legacy registry → `registry.category("...")`
  - Legacy Dialog → `useService("dialog")` + `ConfirmationDialog`
- **17→18**: Import paths stable, enforce `static` class properties
- **18→19**: No changes needed

### Step 10: OWL Templates (`static/src/xml/**/*.xml`)

- Update `t-name` values if component names changed
- Update template inheritance (`t-inherit`, `t-inherit-mode`) if base templates restructured
- Verify component references in templates

### Step 11: SCSS/CSS (`static/src/scss/**/*.scss`, `static/src/css/**/*.css`)

- **16→17**: Bootstrap directional class renames (`ml-*` → `ms-*`, etc.)
- **17→18**: Add dark mode support if needed (CSS custom properties)
- **18→19**: No changes needed

### Step 12: Report Templates (`report/*.xml`)

- `t-raw` → `t-out` (16→17, enforced by 18)
- Update report engine patterns if changed

---

## Phase 5: Migration Scripts

After completing code changes, determine if database migration scripts are needed:

### When to create pre-migrate.py:
- Column renames or type changes in the database
- Schema-level changes needed before ORM updates

### When to create post-migrate.py:
- View XML IDs renamed (e.g., `*_tree` → `*_list`) — update `ir_model_data`
- Constraint name changes (`_sql_constraints` → `models.Constraint`) — drop old PostgreSQL constraints
- Data transformation needed after schema update

### Migration script location:
```
module_name/migrations/<target_version>.0.1.0.0/
├── pre-migrate.py    (if needed)
└── post-migrate.py   (if needed)
```

### Migration script template:
```python
import logging
_logger = logging.getLogger(__name__)

def migrate(cr, version):
    if not version:
        return
    # Migration logic here
```

Reference the existing migration scripts in `auto_backup/migrations/19.0.1.0.0/` for patterns.

**IMPORTANT**: Also update the module's root `__init__.py` if new directories were created (e.g., `migrations/` does NOT need to be imported — it's auto-detected by Odoo).

---

## Phase 6: Verification

After all changes are complete:

1. **Manifest consistency**: Verify every file listed in `data` and `assets` exists on disk
2. **Python syntax**: Read through all modified Python files to check for syntax issues
3. **XML well-formedness**: Verify XML files have proper opening/closing tags
4. **Import validity**: Check that all Python and JS imports reference modules that exist in the target version
5. **No leftover deprecated patterns**: Search the entire module for patterns that should have been migrated:
   - Grep for `_sql_constraints` (if target >= 19)
   - Grep for `attrs=` (if target >= 18)
   - Grep for `<tree` (if target >= 18)
   - Grep for `states=` (if target >= 18)
   - Grep for `name_get` method definitions (if target >= 17)
   - Grep for `t-raw` (if target >= 18)
   - Grep for `numbercall` in XML (if target >= 18)
   - Grep for `type='json'` in controllers (if target >= 17)

---

## Phase 7: Migration Report

Present a clear summary:

### Report Format:
```
## Migration Complete: <module_name> (<source> → <target>)

### Version Hops Applied:
- 16 → 17 ✓
- 17 → 18 ✓
- 18 → 19 ✓

### Files Modified:
- __manifest__.py — version updated, [other changes]
- models/my_model.py — name_get → _compute_display_name, _sql_constraints → models.Constraint
- views/my_views.xml — tree → list, attrs → inline expressions
- [... etc]

### Migration Scripts Created:
- migrations/19.0.1.0.0/pre-migrate.py — drops old constraint names
- migrations/19.0.1.0.0/post-migrate.py — renames view XML IDs

### Manual Review Items:
- [List anything that needs human verification]
- [Ambiguous changes where multiple approaches were possible]
- [External dependencies that couldn't be verified]

### Verification Results:
- [x] No deprecated patterns found
- [x] All manifest files exist on disk
- [x] Python syntax valid
- [ ] XML xpath targets need manual verification (base view may have changed)
```

---

## Important Rules

1. **Read before editing**: Always read a file completely before making changes
2. **Preserve style**: Keep the module's existing code style (quoting, indentation, naming)
3. **One hop at a time**: Complete all changes for version N→N+1 before starting N+1→N+2
4. **Don't add features**: Only make migration-related changes. Don't refactor, optimize, or "improve" code
5. **Flag uncertainty**: If you're unsure about a change, make your best judgment AND flag it in the report for manual review
6. **Test file references**: If the module has test files, apply the same migration patterns to them
7. **Preserve comments**: Keep existing code comments. Only add comments where the migration change is non-obvious
8. **Binary/media files**: Don't touch files in `static/description/` (icons, screenshots) or other binary assets
