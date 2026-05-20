# Odoo Development Guidelines - Indaws/Dynapps Standards

**Source:** Odoo 14.0 - 19.0 Development Best Practices
**Last Updated:** 2026-01-28

## Overview

This document contains comprehensive development guidelines for Odoo modules following Indaws/Dynapps coding standards. These guidelines apply to all Odoo versions from 14.0 to 19.0, with version-specific notes where applicable.

---

## Module Structure Principles

### Isolation and Modularity

- Isolate functionalities in separate modules or methods to maximize reusability
- **ALWAYS** program modules to be inheritable and extensible by others
- Use Mixins for common functionalities or fields used in 3+ models

### Dependencies

- Properly define dependencies between modules in `__manifest__.py`
- When inheriting from a module, it **MUST** be a mandatory dependency
- Avoid circular dependencies

### Naming Convention for Indaws/Dynapps Modules

- **Mandatory prefix:** `indaws_` or `dynapps_`
- **Format:** `<prefix>_<area>_<feature>`
- **Examples:**
  - `indaws_sale` - Main sales module
  - `indaws_sale_margin` - Sales margin extension
  - `indaws_base_sale` - Base sales configuration
  - `dynapps_inventory_tracking` - Inventory tracking

---

## Directory Structure

```
indaws_<module_name>/
├── __init__.py
├── __manifest__.py
├── README.rst
├── controllers/
│   ├── __init__.py
│   └── <module_name>.py         # Main controller (NOT main.py)
├── data/
│   ├── <model_name>_data.xml    # Initial data
│   └── <model_name>_demo.xml    # Demo data
├── models/
│   ├── __init__.py
│   ├── <main_model>.py          # Main model
│   ├── <secondary_model>.py     # Secondary models
│   └── res_partner.py           # Odoo model inheritances
├── report/
│   ├── __init__.py
│   ├── <model>_report.py        # SQL views models
│   ├── <model>_report_views.xml
│   ├── <model>_reports.xml      # Report actions, paperformat
│   └── <model>_templates.xml    # XML report templates
├── security/
│   ├── ir.model.access.csv      # Access rights (always first)
│   ├── <module>_groups.xml      # User groups
│   └── <model>_security.xml     # Record rules
├── static/
│   ├── description/
│   │   └── icon.png
│   ├── lib/                     # External JS libraries
│   └── src/
│       ├── js/
│       ├── scss/
│       └── xml/
├── views/
│   ├── <module>_menus.xml       # Main menus (optional)
│   ├── <model>_views.xml        # Backend views (form, list, kanban...)
│   └── <model>_templates.xml    # Portal/website templates (QWeb)
└── wizard/
    ├── __init__.py
    ├── <transient_model>.py
    └── <transient_model>_views.xml
```

---

## Python Coding Standards

### Import Order (CRITICAL)

**The order MUST be:**

1. Standard library imports (alphabetical)
2. External library imports (alphabetical)
3. Odoo imports (alphabetical within each group)
4. Odoo addons imports (alphabetical)
5. Local relative imports

```python
# ✅ CORRECT
# 1. Standard library
import base64
import logging
import os
from datetime import datetime
from operator import itemgetter

# 2. External libraries
import psycopg2
from dateutil.relativedelta import relativedelta

# 3. Odoo imports (alphabetical after odoo)
import odoo
from odoo import _, api, Command, fields, models
from odoo.exceptions import UserError, ValidationError
from odoo.http import request
from odoo.osv.expression import AND, OR
from odoo.tools import safe_eval

# 4. Odoo addons
from odoo.addons.base.models.res_partner import Partner
from odoo.addons.sale.models.sale_order import SaleOrder

# 5. Local imports
from .utils import helper_function
```

### Odoo Class Structure (Mandatory Order)

```python
class SaleOrder(models.Model):
    # 1. Private attributes
    _name = 'sale.order'
    _description = 'Sale Order'
    _inherit = ['sale.order', 'mail.thread']
    _order = 'date_order desc, id desc'
    _sql_constraints = [
        ('name_unique', 'unique(name, company_id)', 'Order name must be unique!')
    ]

    # 2. Default methods
    @api.model
    def _default_warehouse(self):
        """Get default warehouse for the current user."""
        return self.env.user._get_default_warehouse_id()

    # 3. Field declarations (grouped by type)
    # -- Basic fields
    name = fields.Char(string='Order Reference', required=True)
    date_order = fields.Datetime(string='Order Date', default=fields.Datetime.now)

    # -- Relational fields (Many2one with _id suffix)
    partner_id = fields.Many2one('res.partner', string='Customer', required=True)
    warehouse_id = fields.Many2one('stock.warehouse', default=_default_warehouse)

    # -- One2many/Many2many fields (_ids suffix)
    order_line_ids = fields.One2many('sale.order.line', 'order_id', string='Order Lines')
    tag_ids = fields.Many2many('sale.order.tag', string='Tags')

    # -- Computed fields
    amount_total = fields.Monetary(compute='_compute_amounts', store=True)

    # 4. Compute, inverse, search methods
    @api.depends('order_line_ids.price_subtotal')
    def _compute_amounts(self):
        """Compute the total amounts of the SO."""
        for order in self:
            order.amount_total = sum(order.order_line_ids.mapped('price_subtotal'))

    # 5. Selection methods
    @api.model
    def _selection_state(self):
        """Return available states for the order."""
        return [('draft', 'Draft'), ('done', 'Done')]

    # 6. Constrains methods
    @api.constrains('date_order')
    def _check_date_order(self):
        """Check that order date is not in the future."""
        for order in self:
            if order.date_order > fields.Datetime.now():
                raise ValidationError(_('Order date cannot be in the future.'))

    # 7. Onchange methods
    @api.onchange('partner_id')
    def _onchange_partner_id(self):
        """Update payment terms when partner changes."""
        if self.partner_id:
            self.payment_term_id = self.partner_id.property_payment_term_id

    # 8. CRUD methods
    @api.model_create_multi
    def create(self, vals_list):
        """Override create to set sequence."""
        for vals in vals_list:
            if not vals.get('name'):
                vals['name'] = self.env['ir.sequence'].next_by_code('sale.order')
        return super().create(vals_list)

    def write(self, vals):
        """Override write to track changes."""
        res = super().write(vals)
        if 'state' in vals:
            self._track_state_change(vals['state'])
        return res

    def unlink(self):
        """Prevent deletion of confirmed orders."""
        if any(order.state == 'sale' for order in self):
            raise UserError(_('Cannot delete confirmed orders.'))
        return super().unlink()

    # 9. Action methods (action_ prefix)
    def action_confirm(self):
        """Confirm the sale order."""
        self.ensure_one()
        self.write({'state': 'sale'})
        return True

    # 10. Business methods
    def _prepare_invoice(self):
        """Prepare invoice values from sale order."""
        self.ensure_one()
        return {
            'partner_id': self.partner_id.id,
            'origin': self.name,
        }
```

### Naming Conventions

#### Models

```python
# Main model (singular)
_name = 'sale.order'  # ✅ Correct
_name = 'sale.orders'  # ❌ Incorrect (no plural)

# Transient/Wizard
_name = 'sale.order.make.invoice'  # ✅ <base_model>.<action>

# Report
_name = 'sale.report'  # ✅ <base_model>.report
```

#### Fields

```python
# Many2one → _id suffix
partner_id = fields.Many2one('res.partner')
order_id = fields.Many2one('sale.order')

# One2many/Many2many → _ids suffix
line_ids = fields.One2many('sale.order.line', 'order_id')
tag_ids = fields.Many2many('sale.tag')

# Boolean → is_, has_, can_
is_confirmed = fields.Boolean()
has_lines = fields.Boolean()
can_edit = fields.Boolean()

# Date/Datetime → _date, _datetime
order_date = fields.Date()
confirmation_datetime = fields.Datetime()
```

#### Methods

```python
# Compute → _compute_<field_name>
def _compute_amount_total(self):

# Search → _search_<field_name>
def _search_partner_name(self, operator, value):

# Default → _default_<field_name>
def _default_company_id(self):

# Selection → _selection_<field_name>
def _selection_state(self):

# Onchange → _onchange_<field_name>
def _onchange_partner_id(self):

# Constrains → _check_<constraint_name>
def _check_date_order(self):

# Action → action_<description>
def action_confirm(self):
def action_send_email(self):

# Private/Business → _<description>
def _prepare_invoice_values(self):
def _get_default_warehouse(self):
```

---

## Version-Specific API Changes

### Odoo 19.0 Changes

#### 1. `@api.returns` Decorator Removed

```python
# ❌ REMOVED — AttributeError: module 'odoo.api' has no attribute 'returns'
@api.returns('self', lambda value: value.id)
def copy(self, default=None):
    return super().copy(default=default)

# ✅ CORRECT — Just return normally
def copy(self, default=None):
    return super().copy(default=default)
```

**Detection:** `grep -rn "@api.returns" models/`

#### 2. `@api.private` Decorator (Since 18.2)

```python
# ✅ NEW — Mark methods as non-callable via external API (JSON-2, JSON-RPC)
@api.private
def _internal_computation(self):
    """Internal method that should not be exposed to external integrations."""
    return self._compute_something()
```

Use for any method that should only be called internally, not via external API calls.

#### 3. Security Groups: `res.groups.privilege` Model

```xml
<!-- ❌ WRONG in 19.0 — category_id and users no longer exist on res.groups -->
<record id="group_user" model="res.groups">
    <field name="category_id" ref="module_category_x"/>
    <field name="users" eval="[(4, ref('base.user_admin'))]"/>
</record>

<!-- ✅ CORRECT in 19.0 — Use res.groups.privilege + privilege_id + user_ids -->
<record id="res_groups_privilege_x" model="res.groups.privilege">
    <field name="name">My Feature</field>
    <field name="sequence">100</field>
    <field name="category_id" ref="module_category_x"/>
</record>

<record id="group_user" model="res.groups">
    <field name="privilege_id" ref="res_groups_privilege_x"/>
    <field name="user_ids" eval="[(4, ref('base.user_admin'))]"/>
</record>
```

#### 4. `res.users.groups_id` → `group_ids`

```xml
<!-- ❌ WRONG in 19.0 — AttributeError on user.groups_id -->
<field name="domain_force">[('group_id', 'in', user.groups_id.ids)]</field>

<!-- ✅ CORRECT in 19.0 -->
<field name="domain_force">[('group_id', 'in', user.group_ids.ids)]</field>
```

```python
# ❌ WRONG in 19.0
if group in self.env.user.groups_id:

# ✅ CORRECT in 19.0
if group in self.env.user.group_ids:
```

#### 5. `base_import.Import` Class Renamed

```python
# ❌ WRONG in 19.0 — ImportError
from odoo.addons.base_import.models.base_import import Import

# ✅ CORRECT in 19.0
from odoo.addons.base_import.models.base_import import Base_ImportImport as Import
```

#### 6. Cron with `_commit_progress()` for Batch Processing

```python
# ✅ NEW — Progress tracking for long-running crons
def _cron_process_batch(self, *, limit=300):
    """Process records in batches with commit and progress reporting."""
    domain = [('state', '=', 'pending')]
    records = self.search(domain, limit=limit)
    records._process()
    remaining = 0 if len(records) < limit else self.search_count(domain)
    self.env['ir.cron']._commit_progress(len(records), remaining=remaining)
```

Benefits: intermediate commits, progress visible in UI, auto-rescheduling if remaining > 0.

#### 7. `formatted_read_group` for Public API (Since 18.2)

```python
# For backend (internal) use — unchanged
data = self.env['sale.order']._read_group(
    [('state', '=', 'sale')],
    ['partner_id'],
    ['amount_total:sum', '__count'],
)

# ✅ NEW — For external/RPC-exposed methods, use formatted_read_group
data = self.env['sale.order'].formatted_read_group(
    [('state', '=', 'sale')],
    ['partner_id'],
    ['amount_total:sum', '__count'],
)
```

#### 8. `record._cr`, `_context`, `_uid` Deprecated

```python
# ❌ DEPRECATED in 19.0
cr = self._cr
ctx = self._context
uid = self._uid

# ✅ CORRECT
cr = self.env.cr
ctx = self.env.context
uid = self.env.uid
```

#### 9. `odoo.Domain` API (Since 18.1)

```python
# ✅ NEW — Domain manipulation and composition
from odoo import Domain

domain = Domain("field", "=", value) & Domain("other", "!=", False)
combined = domain | Domain("state", "in", ["draft", "sent"])
```

---

### Odoo 18.0+ Changes

#### 1. `display_name` instead of `name_get()` (Since 16.4)

```python
# ❌ DEPRECATED - name_get() is deprecated
def name_get(self):
    return [(rec.id, f"[{rec.code}] {rec.name}") for rec in self]

# ✅ CORRECT - Override _compute_display_name
def _compute_display_name(self):
    for rec in self:
        rec.display_name = f"[{rec.code}] {rec.name}"

# ✅ CORRECT - Read display_name instead of calling name_get()
partner_names = self.env['res.partner'].browse(ids).mapped('display_name')
```

#### 2. `_search_display_name` for name search (Since 18.0)

```python
# ✅ Odoo 18.0 - Implement custom name search via _search_display_name
def _search_display_name(self, operator, value):
    """Search by name or code."""
    return ['|', ('name', operator, value), ('code', operator, value)]
```

#### 3. `aggregator` instead of `group_operator` (Since 17.2)

```python
# ❌ DEPRECATED
amount = fields.Float(group_operator='sum')

# ✅ CORRECT - Use aggregator
amount = fields.Float(aggregator='sum')
```

#### 4. `_read_group()` new signature (Since 16.3)

```python
# ❌ OLD signature (Odoo <= 16.2)
data = self._read_group(domain, fields=['partner_id', 'amount:sum'], groupby=['partner_id'])

# ✅ NEW signature (Odoo >= 16.3)
data = self._read_group(
    domain=[('state', '=', 'done')],
    groupby=['partner_id'],
    aggregates=['amount:sum', '__count']
)
# Returns: [(partner_record, amount_sum, count), ...]
```

### Computing Count Fields - Performance Best Practice

**ALWAYS use `_read_group()` instead of `len()` to avoid N+1 queries:**

```python
# ❌ INCORRECT - Creates N queries (one per record)
@api.depends('invoice_ids')
def _compute_invoice_count(self):
    for partner in self:
        partner.invoice_count = len(partner.invoice_ids)

# ✅ CORRECT - Single query for all records using _read_group
def _compute_invoice_count(self):
    # Initialize all counts to 0
    for partner in self:
        partner.invoice_count = 0

    # Single grouped query for all partners
    if self.ids:
        data = self.env['account.move']._read_group(
            [('partner_id', 'in', self.ids)],
            ['partner_id'],
            ['__count']
        )
        # Create mapping dictionary
        count_data = {partner.id: count for partner, count in data}
        # Assign counts
        for partner in self:
            partner.invoice_count = count_data.get(partner.id, 0)
```

---

## Python Best Practices

### Dictionary and List Creation

```python
# ❌ INCORRECT - Don't use .clone()
new_dict = my_dict.clone()
new_list = old_list.clone()

# ✅ CORRECT
new_dict = dict(my_dict)
new_list = list(old_list)

# ✅ CORRECT - Create with values
my_dict = {'foo': 3, 'bar': 4}

# ✅ Update dict with multiple values
my_dict.update(foo=3, bar=4, baz=5)
```

### Translation _() - Critical Rules

```python
_ = self.env._

# ✅ CORRECT - Literal strings with named parameters
error = _('This record is locked!')
error = _('Record %s cannot be modified!', record)
error = _('Record %(name)s cannot be modified', name=record.name)

# ❌ INCORRECT - Formatting before translation (DOESN'T WORK)
error = _('Record %s cannot be modified!' % record)

# ❌ INCORRECT - Dynamic concatenation (DOESN'T WORK)
error = _("'" + question + "' \n")
```

### Extensibility (Think Extendable)

```python
# ❌ INCORRECT - Hardcoded logic that can't be extended
def action(self):
    partners = self.env['res.partner'].search(complex_domain)
    emails = partners.filtered(lambda r: arbitrary_criteria).mapped('email')

# ✅ CORRECT - Small and extensible methods
def action(self):
    partners = self.env['res.partner'].search(self._get_partner_domain())
    emails = partners.filtered(lambda r: r._filter_partners()).mapped('email')

def _get_partner_domain(self):
    """Return domain to filter partners. Override to customize."""
    return [('is_company', '=', True)]

def _filter_partners(self):
    """Return True if partner should be included. Override to customize."""
    self.ensure_one()
    return bool(self.email)
```

### Absolute Prohibitions

```python
# ❌ NEVER do cr.commit() manually
# The framework manages transactions automatically.

# ❌ NEVER use direct SQL if there's an ORM alternative

# ❌ NEVER create custom decorators (use Odoo's ones)
```

---

## XML/View Guidelines

### XML IDs Naming

#### Views

```xml
<record id="<model_name>_view_<view_type>" model="ir.ui.view">
<!-- Examples -->
<record id="sale_order_view_form" model="ir.ui.view">
<record id="sale_order_view_list" model="ir.ui.view">
<record id="sale_order_view_kanban" model="ir.ui.view">
<record id="sale_order_view_search" model="ir.ui.view">
```

#### View Inheritances

```xml
<!-- USE the SAME ID as the original (the module prefix makes it unique) -->
<!-- name must contain .inherit.<module> -->
<record id="model_view_form" model="ir.ui.view">
    <field name="name">model.view.form.inherit.module2</field>
    <field name="inherit_id" ref="module1.model_view_form"/>
    ...
</record>
```

#### Actions

```xml
<!-- Main action -->
<record id="<model_name>_action" model="ir.actions.act_window">
    <field name="name">Model Main Action</field>

<!-- Secondary actions with descriptive suffix -->
<record id="<model_name>_action_<detail>" model="ir.actions.act_window">
```

#### Security

```xml
<!-- Groups: <module>_group_<group_name> -->
<record id="indaws_sale_group_user" model="res.groups">

<!-- Rules: <model>_rule_<concerned_group> -->
<record id="sale_order_rule_user" model="ir.rule">
```

### Shortcut Tags (Preferred)

```xml
<!-- ✅ PREFERRED - Use <menuitem> instead of <record> -->
<menuitem
    id="model_name_menu_root"
    name="Main Menu"
    sequence="5"
/>

<!-- ✅ PREFERRED - Use <template> for QWeb views -->
<template id="portal_my_home" inherit_id="portal.portal_my_home">
    <xpath expr="..." position="inside">
        ...
    </xpath>
</template>
```

---

## __manifest__.py Format

```python
# Part of Indaws Business Solutions S.L.
# See LICENSE file for full copyright and licensing details.
{
    'name': 'inDAWS: Module Name',
    'summary': 'Short description',
    'description': """
        Long description of the module.
        Can span multiple lines.
    """,
    'category': 'Sales',
    'version': '18.0.1.0.0',  # <odoo_version>.<major>.<minor>.<patch>.<build>
    'depends': [
        # Odoo
        'sale',
        'stock',
        # inDAWS
        'indaws_base',
        'indaws_base_sale',
    ],
    'external_dependencies': {
        'python': ['numpy', 'requests'],
    },
    'author': 'Indaws Business Solutions S.L.',
    'website': 'https://www.indaws.es',
    'license': 'LGPL-3',
    'data': [
        # Security (first)
        'security/ir.model.access.csv',
        'security/indaws_sale_groups.xml',
        # Data
        'data/ir_sequence.xml',
        # Views
        'views/sale_order_views.xml',
        'views/menus.xml',
        # Reports
        'report/sale_report.xml',
    ],
    'demo': [
        'demo/sale_order_demo.xml',
    ],
    'assets': {
        'web.assets_backend': [
            'indaws_sale/static/src/**/*.js',
            'indaws_sale/static/src/**/*.xml',
            'indaws_sale/static/src/**/*.scss',
        ],
    },
    'installable': True,
    'auto_install': False,
    'application': False,
}
```

---

## User Experience (UX) Guidelines

### Configurability

- Prefer configuration over hardcoding (texts, images, values)
- Use System Parameters for configurable global values
- Allow customization in Settings when it makes sense

### Fields and Help

```python
# ✅ Use help on fields for contextual assistance
field_name = fields.Char(
    string='Field Label',
    help='Explanation of what this field does and how to use it'
)

# ✅ Descriptive and useful error messages
raise UserError(_(
    'Cannot confirm order %(order)s: no lines found.\n'
    'Please add at least one product before confirming.',
    order=self.name
))
```

---

## Code Quality Standards

### Format

- **Maximum line length:** 88 characters (Black standard)
- **Indentation:** 4 spaces (no tabs)
- **Strings:** Single quotes for short strings, double for docstrings
- **Two blank lines** to separate top-level functions/classes
- **One blank line** to separate methods within a class

### Tools (execution order)

1. **Black**: Automatic formatter (applies PEP 8 with 88 characters)
2. **isort**: Sorts imports (profile=black)
3. **Flake8**: Linter (E501 disabled, Black handles it)

---

## Performance Best Practices (Official)

### Batch Operations — Avoid N+1 Queries

```python
# ❌ BAD — N queries inside loop
def _compute_count(self):
    for record in self:
        record.count = other_model.search_count([('related_id', '=', record.id)])

# ✅ GOOD — Single grouped query
def _compute_count(self):
    domain = [('related_id', 'in', self.ids)]
    counts_data = other_model._read_group(domain, ['related_id'], ['__count'])
    mapped_data = dict(counts_data)
    for record in self:
        record.count = mapped_data.get(record, 0)
```

### Batch Create — Accumulate values

```python
# ❌ BAD — Multiple create() calls
for name in names:
    model.create({'name': name})

# ✅ GOOD — Single batch
model.create([{'name': n} for n in names])
```

### Prefetch — Browse together

```python
# ❌ BAD — Individual queries per record
for record_id in record_ids:
    record = model.browse(record_id)
    record.foo  # One query per record

# ✅ GOOD — Batch prefetching
records = model.browse(record_ids)
for record in records:
    record.foo  # Single query for entire set
```

### Use `set` for membership tests

```python
# ❌ BAD — O(n²) with list
invalid_ids = self.search(domain).ids
for record in self:
    if record.id in invalid_ids: ...  # Linear scan

# ✅ GOOD — O(n) with set
invalid_ids = set(self.search(domain).ids)
for record in self:
    if record.id in invalid_ids: ...  # Constant time
```

---

## References

- **Odoo Official Documentation:** https://www.odoo.com/documentation/19.0/developer.html
- **ORM Changelog:** https://www.odoo.com/documentation/19.0/developer/reference/backend/orm/changelog.html
- **JSON-2 API:** https://www.odoo.com/documentation/19.0/developer/reference/external_api.html
- **Coding Guidelines:** https://www.odoo.com/documentation/19.0/contributing/development/coding_guidelines.html
- **PEP 8:** https://peps.python.org/pep-0008/
- **PEP 257:** https://peps.python.org/pep-0257/
