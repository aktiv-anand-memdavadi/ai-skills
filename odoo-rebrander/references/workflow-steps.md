# Workflow Steps — Detailed Reference

## STEP 1: Reception and Analysis [STOP]

1. **Ask User:** "Which module(s) from `/dynapps/indaws-odoo-ce` or `/dynapps/indaws-odoo-ee` should we refactor today?"

2. **Analyze Source Code:**
   - Read `__manifest__.py` to understand dependencies
   - List all models defined in the module
   - Identify views, actions, menus, and security rules
   - Check for external integrations or data files

3. **Propose Refactoring Plan:**
   - New technical module name
   - List of models to rename (Old → New)
   - List of critical views to modify
   - Dependencies to update in manifest
   - Migration complexity assessment

4. **STOP HERE** — Wait for user confirmation.

---

## STEP 2: Code Refactoring

1. **Copy Module** to target directory with new folder name:
   - Source: `/dynapps/indaws-odoo-ce/<old_module>`
   - Target: `/dynapps/dynapps-odoo-ce/<new_module>`

2. **Apply Text Substitutions:**
   - Replace `indaws_` prefix in module name
   - Update model names (database tables)
   - Refactor XML IDs and external references
   - Clean up view inheritance xpath references
   - Update action and menu references
   - Fix security rules in CSV
   - Update translations in `.po` files

3. **Update `__manifest__.py`:**
   - New module name, description, summary
   - Clean dependencies (remove `indaws_*`, add `dynapps_*`)
   - Update author from "Indaws" to "Dynapps"

4. **Rename Python Files** if needed to match new naming conventions

5. **Validate Syntax:** Python imports, XML well-formed, CSV structure

---

## STEP 3: Migration Script Creation

**CRITICAL:** Read `claude-docs/odoo-rebrander/upgradelib.md` and `click-odoo.md` before writing scripts.

### Migration Structure
```
/dynapps/upgrade/
├── upgrade.py              # Central migration orchestrator
├── indaws_base.py          # Per-module migration
├── indaws_<module>.py
└── ...
```

### Each migration script must:
1. Use upgrade-util library (`from odoo.upgrade import util`)
2. Handle module renaming (`rename_module()`)
3. Map old data to new schemas (`rename_model()`, `rename_xmlid()`)
4. Ensure referential integrity (FKs, computed fields, domains)
5. Follow click-odoo patterns for execution

### Central upgrade.py
```python
import click_odoo
from . import indaws_base, indaws_api, indaws_inventory

def migrate(env):
    indaws_base.migrate(env)
    indaws_api.migrate(env)
    indaws_inventory.migrate(env)
```

### Template
```python
from odoo.upgrade import util

def migrate(cr, version):
    util.rename_module(cr, 'indaws_inventory', 'dynapps_inventory')
    util.rename_model(cr, 'indaws.stock.picking', 'stock.process.picking')
    util.rename_xmlid(cr,
        'indaws_inventory.view_picking_form',
        'dynapps_inventory.view_process_picking_form')
```

### Execution
```bash
click-odoo -d <database> -c <config> --load=/dynapps/upgrade/upgrade.py
```
Order: backup → run upgrade.py → verify → uninstall old → install new → test
