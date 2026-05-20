# Common Migration Patterns

This file documents codebase-specific conventions and patterns that apply across all version migrations in this project.

---

## 1. Version String Format

All modules in this project follow the Odoo standard version format:

```
"<odoo_major>.0.<module_major>.<module_minor>.<patch>"
```

**Examples:**
- `"16.0.1.0.0"` — Odoo 16, module version 1.0.0
- `"19.0.1.0.0"` — Odoo 19, module version 1.0.0

When migrating, update ONLY the Odoo major version prefix. Keep the module version digits unchanged unless the user requests otherwise.

---

## 2. Standard Module Structure

```
module_name/
├── __manifest__.py          # Module metadata (ALWAYS exists)
├── __init__.py              # Root Python init (ALWAYS exists)
├── models/                  # ORM models (most modules)
│   ├── __init__.py
│   └── *.py
├── views/                   # XML view definitions (most modules)
│   └── *.xml
├── wizard/                  # Transient models + wizard views
│   ├── __init__.py
│   └── *.py, *.xml
├── security/                # Access control
│   ├── ir.model.access.csv
│   └── *.xml               # Record rules, groups
├── data/                    # Initial data, cron jobs, email templates
│   └── *.xml
├── controllers/             # HTTP endpoints (some modules)
│   ├── __init__.py
│   └── *.py
├── static/                  # Frontend assets (some modules)
│   ├── description/         # Module icon + screenshots
│   └── src/
│       ├── js/ or components/   # OWL components
│       ├── xml/                 # OWL templates
│       ├── scss/ or css/        # Styles
│       └── ...
├── report/                  # QWeb report templates (some modules)
│   └── *.xml, *.py
└── migrations/              # Version migration scripts (when needed)
    └── <version>/
        ├── pre-migrate.py
        └── post-migrate.py
```

---

## 3. Root `__init__.py` Pattern

The root `__init__.py` imports whichever subdirectories exist:

```python
from . import models
from . import wizard       # if wizard/ exists
from . import controllers  # if controllers/ exists
from . import report       # if report/ exists
```

Each subdirectory's `__init__.py` imports its Python files:

```python
from . import project
from . import project_task
from . import hr_employee
```

---

## 4. Manifest Conventions

### Quoting Style
- **Aktiv modules** (`ak_*`, `aktiv_*`, `pms_tool`, etc.): Use **double quotes** throughout the manifest
- **MuK modules** (`muk_web_*`): Use **single quotes** throughout the manifest
- **RULE**: Preserve whichever quoting convention the module already uses. Do NOT convert quotes.

### Common Manifest Keys
```python
{
    "name": "Module Name",
    "version": "19.0.1.0.0",
    "summary": """Short description""",
    "description": """Longer description""",
    "author": "Aktiv Software",
    "company": "Aktiv Software",
    "website": "https://aktivsoftware.com",
    "category": "category_name",
    "license": "OPL-1",              # or "AGPL-3", "LGPL-3"
    "depends": ["base", "other_module"],
    "data": [
        "security/security.xml",     # Security files BEFORE views
        "security/ir.model.access.csv",
        "data/data.xml",
        "views/views.xml",
        "wizard/wizard.xml",
    ],
    "installable": True,
    "application": True,             # or False
    "auto_install": False,
    "assets": {                      # Only if module has JS/CSS
        "web.assets_backend": [...]
    },
}
```

---

## 5. Asset Declaration Styles

Three styles are used in this project. Preserve the module's existing style:

### Style 1: Explicit File List (most common)
```python
"assets": {
    "web.assets_backend": [
        "module_name/static/src/css/dashboard.css",
        "module_name/static/src/js/dashboard.js",
        "module_name/static/src/xml/dashboard_template.xml",
    ],
}
```

### Style 2: Glob with `after` Tuple (learning modules)
```python
"assets": {
    "web.assets_backend": [
        ("after", "web/static/src/webclient/**/*", "module_name/static/src/**/*"),
    ],
}
```

### Style 3: Glob Patterns (MuK modules)
```python
"assets": {
    "web.assets_backend": [
        "module_name/static/src/webclient/**/*.js",
        "module_name/static/src/webclient/**/*.xml",
        "module_name/static/src/webclient/**/*.scss",
    ],
}
```

---

## 6. OWL Component Patterns

Three OWL component styles exist in this codebase:

### Style 1: Static Class Properties (modern, preferred)
```javascript
/** @odoo-module **/
import { Component, useState, onMounted } from "@odoo/owl";
import { registry } from "@web/core/registry";
import { useService } from "@web/core/utils/hooks";

export class MyComponent extends Component {
    static template = "module_name.TemplateName";
    static components = { ChildComponent };

    setup() {
        this.orm = useService("orm");
        this.actionService = useService("action");
    }
}
registry.category("actions").add("module_name.action_tag", MyComponent);
```

### Style 2: Prototype Assignment (older but valid)
```javascript
/** @odoo-module **/
import { Component, onWillStart } from "@odoo/owl";
import { registry } from "@web/core/registry";

export class MyDashboard extends Component {
    setup() { /* ... */ }
}
MyDashboard.template = "module_name.Dashboard";
registry.category("actions").add("module_name.dashboard", MyDashboard);
```

### Style 3: Patching (for extending existing components)
```javascript
/** @odoo-module **/
import { patch } from "@web/core/utils/patch";
import { SomeComponent } from "@web/some/path";

patch(SomeComponent.prototype, {
    setup() {
        super.setup(...arguments);
        // additional setup
    },
});
```

**RULE**: Preserve the module's existing OWL style. Do not convert between styles unless the target version requires it.

---

## 7. Controller Patterns

```python
from odoo import http
from odoo.http import request

class MyController(http.Controller):

    @http.route('/my/path', type='http', auth='user', website=True)
    def my_page(self, **kwargs):
        return request.render('module.template', values)

    @http.route('/my/api', type='jsonrpc', auth='user')
    def my_api(self, **kwargs):
        return {'result': 'data'}
```

---

## 8. Security File Patterns

### ir.model.access.csv
```csv
id,name,model_id:id,group_id:id,perm_read,perm_write,perm_create,perm_unlink
access_my_model_user,my.model.user,model_my_model,base.group_user,1,1,1,0
access_my_model_manager,my.model.manager,model_my_model,module.group_manager,1,1,1,1
```

### Record Rules (XML)
```xml
<record id="rule_name" model="ir.rule">
    <field name="name">Rule Name</field>
    <field name="model_id" ref="model_my_model"/>
    <field name="domain_force">[('company_id', 'in', company_ids)]</field>
    <field name="groups" eval="[(4, ref('base.group_user'))]"/>
</record>
```

---

## 9. Migration Script Pattern

Reference: `auto_backup/migrations/19.0.1.0.0/`

### pre-migrate.py (runs BEFORE ORM updates schema)
```python
def migrate(cr, version):
    if not version:
        return
    # Schema changes: column renames, drops, type changes
```

### post-migrate.py (runs AFTER ORM updates schema)
```python
import logging
_logger = logging.getLogger(__name__)

def migrate(cr, version):
    if not version:
        return
    # Data migration: XML ID renames, constraint renames
    cr.execute("""
        UPDATE ir_model_data
        SET name = 'new_xml_id'
        WHERE module = 'module_name' AND name = 'old_xml_id'
    """)
```

---

## 10. File Naming Conventions

- Python files match model names: `hr_employee.py` for `hr.employee`
- XML view files match model names: `hr_employee_views.xml`
- View XML IDs follow: `<model_name_underscored>_view_<type>` (e.g., `project_task_view_list`)
- Action XML IDs: `<model_name>_action` or `action_<descriptive_name>`
