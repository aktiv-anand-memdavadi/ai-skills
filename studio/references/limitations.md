# Odoo Studio Limitations Reference

> Consulted during feasibility checks. If a requirement maps to any item below,
> flag it immediately and offer the listed workaround or declare it out-of-scope.

---

## What Studio CANNOT Do

### Fields Limitations

- **Cannot create stored computed fields with proper `@api.depends`.**
  Stored computed fields added through Studio only recompute on a direct write
  to the record itself. They do NOT recompute when a dependent field on a
  related model changes. This makes them unreliable for any cross-model
  dependency (e.g., summing child line amounts onto a parent header). Treat
  Studio stored computed fields as "recompute on self-write only."

- **Cannot add Python constraints (`@api.constrains`) to existing models.**
  There is no mechanism in Studio to attach a constrains decorator to a model
  method. Validation logic must be approximated through automated actions.

- **Cannot modify `_sql_constraints`.**
  SQL-level unique or check constraints are defined in Python model classes.
  Studio has no interface to add or alter them.

- **Cannot create fields on models backed by SQL views.**
  Models whose `_auto = False` (backed by `CREATE VIEW`) do not have a real
  table. Studio cannot add columns to a view; attempting to do so will raise a
  database error or silently fail.

- **Cannot override `_compute`, `_inverse`, or `_search` methods on existing fields.**
  Replacing or extending the compute logic of a field defined in a standard
  module requires a Python override in a custom module. Studio cannot inject
  method-level code into an existing field definition.

- **Cannot create property fields (company-dependent fields).**
  Fields with `company_dependent=True` require a Python field declaration.
  Studio does not expose this attribute.

- **One2many requires an existing Many2one inverse field on the target model.**
  When adding a One2many through Studio, the comodel must already have a
  Many2one pointing back. If it does not, Studio creates an auto-generated
  lines model (`x_studio_*`) with the inverse field. This auto-generated model
  is limited — it has no business logic, no constraints, and no workflow.

- **Cannot add selection values to existing non-Studio selection fields without
  a custom module.** Standard selection fields (e.g., `sale.order` `state`)
  have their options defined in Python. Studio can only extend selection
  options on fields it created (`x_studio_*` fields).

### Views Limitations

- **Cannot create custom JS/OWL widgets.**
  Only built-in widgets shipped with Odoo are available. There is no way to
  register a new OWL component or widget through Studio.

- **Cannot modify controllers or website/portal pages.**
  Studio operates exclusively on backend (web client) views. Website pages,
  portal templates, and HTTP controllers are out of scope.

- **Cannot modify the POS interface in v16/v17.**
  The Point of Sale UI is a standalone OWL application. Studio has limited
  support for POS customization starting in v18 only.

- **Cannot create entirely new view types.**
  Studio can add fields and modify layouts within existing view types (form,
  list, kanban, etc.) but cannot define a new view type (e.g., a custom
  dashboard or map view).

- **Cannot modify views of transient models (wizards) directly.**
  Wizard views (`ir.actions.act_window` targeting `TransientModel` subclasses)
  are not listed in Studio's model/view selector. Modifying them requires the
  XML resource editor or a custom module.

- **Cannot add custom client actions or systray items.**
  Client actions (`ir.actions.client`) backed by custom JS and systray
  components require OWL code. Studio cannot create these.

- **Cannot modify the navbar or main menu structure beyond adding menu items.**
  The main application switcher, top bar, and debug menu are part of the web
  client chrome. Studio can add new menu entries and rearrange existing ones
  but cannot alter the navbar layout or inject custom elements into it.

### Automations Limitations

- **Python code cannot import external Python packages.**
  Server actions and automated actions execute inside `safe_eval`, which
  restricts imports to a small whitelist (`datetime`, `dateutil`, `time`,
  `json`, `re`, `base64`, etc.). Any package not in the whitelist is
  inaccessible.

- **Cannot create new ORM methods on existing models.**
  Studio cannot add a callable method to a model class. All logic must live
  inside server action / automated action code blocks.

- **Cannot override existing ORM methods (`create`, `write`, `unlink`,
  `_compute_*`).**
  Method-level overrides require Python inheritance in a custom module. Studio
  automated actions can react *after* these methods run but cannot replace or
  wrap them.

- **Cannot use the `@api.onchange` decorator.**
  Note: the `on_change` trigger in `base.automation` is a different mechanism.
  It fires in the UI before save and does NOT correspond to `@api.onchange`.
  True `@api.onchange` methods require a Python class definition.

- **Webhook automations: cannot customize the endpoint path.**
  The URL is auto-generated by Odoo. There is no way to set a human-readable
  or stable path. External systems must read the generated URL after creation.

- **Cannot access `request` or HTTP context in automations.**
  Server actions run outside an HTTP request context. Objects like
  `http.request`, headers, cookies, and session data are unavailable.

- **Automated actions cannot return actions to the UI.**
  An automated action triggered by `base.automation` runs server-side and
  cannot push a client action, open a wizard, or display a notification to the
  user. Exception: server actions explicitly triggered from a button in the UI
  *can* return an `ir.actions.*` dict.

- **Cannot define custom decorators or mixins.**
  Python class composition (mixins, abstract models, decorator patterns)
  requires a custom module.

### Reports Limitations

- **Cannot modify report rendering Python model logic.**
  Reports with a dedicated Python rendering class
  (`report.module.report_name`) execute custom data preparation before
  rendering. Studio cannot alter that Python logic.

- **Cannot add entirely new report types.**
  Studio can duplicate an existing report and modify the copy, or edit an
  existing report in-place. It cannot create a report from a blank template
  with a novel structure.

- **Cannot change paper format per-report via Studio.**
  Paper format is set in Settings > Technical > Reports > Paper Format.
  Studio does not expose this setting in the report editor.

- **Complex table restructuring is very difficult with XPath alone.**
  Rearranging `<thead>`, `<tbody>`, and `<tr>` elements across nested tables
  via XPath inheritance is fragile and error-prone. Significant structural
  changes to report tables generally require a full QWeb template override.

- **Cannot use custom fonts or CSS beyond what the report framework supports.**
  The wkhtmltopdf rendering engine has limited CSS support. Custom font
  loading is unreliable, and advanced CSS features (flexbox, grid) may not
  render correctly.

- **Cannot create Excel/CSV export reports.**
  Studio only supports QWeb-to-PDF reports. Excel (`xlsx`) and CSV report
  generation requires a custom module using a library like `xlsxwriter`.

- **Cannot modify the external layout header/footer per-report.**
  The external layout (`web.external_layout`) is shared across all reports in
  a company. Changing it in Studio affects every report, not just the target
  one.

### Access & Security Limitations

- **Cannot create row-level security based on computed fields.**
  Record rule domains are evaluated as SQL `WHERE` clauses. Only stored fields
  can appear in record rule domains. Non-stored computed fields, Python
  expressions, and method calls are not supported.

- **Cannot modify Python-level access checks.**
  Methods like `_check_company`, `_check_access_rights`, and
  `_check_access_rule` are Python-level hooks. Studio cannot override them.

- **Cannot add 2FA requirements per group.**
  Two-factor authentication policies are global settings, not group-level
  settings. Studio cannot enforce 2FA for a specific security group.

- **Cannot modify `ir.rule` evaluation logic.**
  Record rules evaluate domain expressions. Custom evaluation logic (e.g.,
  time-based access, IP-based restrictions) requires Python code in a custom
  module.

- **Cannot create custom decorators like `@check_access_rights`.**
  Security decorators are Python constructs. Studio has no mechanism to define
  or apply them.

### General Limitations

- **All Studio customizations live in a single `studio_customization` module.**
  Every field, view, automation, and report change is bundled into one module.
  This creates migration risk: upgrading Odoo or installing new apps can
  conflict with Studio's accumulated changes. There is no way to split Studio
  customizations into separate logical modules.

- **Cannot modify the web client (JS/OWL components, webclient, action
  manager).** Any change to the web client framework — custom widgets, action
  managers, service workers, notification systems — requires a custom module.

- **Cannot create or modify website pages, ecommerce, or portal views.**
  The website builder and portal are separate from the backend. Studio does
  not interact with them.

- **Cannot modify mail templates' underlying rendering logic.**
  Email templates (`mail.template`) use Jinja/QWeb rendering. Studio can edit
  the template body but cannot modify the Python rendering pipeline or add
  custom rendering context variables.

- **Cannot create custom PDF/Excel report engines.**
  Report engines (e.g., `py3o`, `aeroo`, custom `xlsx`) require Python
  classes registered as report services. Studio cannot define these.

- **Cannot create custom cron job Python methods.**
  Scheduled actions created in Studio can run Python code blocks (via
  `ir.actions.server`), but they cannot define a proper `ir.cron` method
  reference pointing to a model method.

- **Cannot create new models with `_inherit` (model inheritance).**
  Studio can create new standalone models (`x_studio_*`) and add fields to
  existing models. It cannot create a model that inherits from another using
  `_inherit` or `_inherits` (delegation inheritance).

- **Studio export/import can lose data references if not careful.**
  Exporting and re-importing Studio customizations across databases can break
  `ir.model.data` XML IDs, orphan fields, or duplicate records if external
  IDs do not match.

---

## Common Gotchas

1. **Stored computed fields without proper dependencies.**
   The value goes stale when related records change because Studio cannot
   define `@api.depends` across models. A field computing a sum from order
   lines will not update when a line amount changes — only when the parent
   order itself is written to.

2. **XPath expressions that break after module upgrades.**
   A base view structure may change between Odoo versions or after a module
   update. XPath selectors that target a specific element position or
   attribute will fail silently or raise errors if the base view shifts.

3. **Automated actions with `on_write` that write to the same record.**
   This causes an infinite loop: the write triggers the action, which writes
   again, which triggers the action again. Always include an if-guard that
   checks whether the value actually needs to change before writing.

4. **Many2many relation table name collisions.**
   Studio v18 automatically prevents M2M relation table collisions by appending
   `_1`, `_2`, etc. to the relation table name. In earlier versions, this may
   require manually setting the `relation` attribute via the XML editor.

5. **Export/import of Studio customizations can lose data references.**
   XML IDs generated by Studio may not match between source and target
   databases. Always verify `ir.model.data` integrity after import.

6. **`ir.default` values set in Studio may not migrate properly.**
   Default values stored via `ir.default` are tied to field references. If a
   field is renamed or the model changes during a version migration, the
   defaults become orphaned.

7. **Studio field names have a 63-character limit.**
   Including the `x_studio_` prefix (9 characters), only 54 characters remain
   for the descriptive part. PostgreSQL truncates identifiers at 63 characters
   silently, which can cause collisions or unexpected behavior.

8. **Automated actions with `on_time` trigger skip records with an empty date
   field.** If the trigger date field is blank on a record, that record is
   never picked up by the scheduler. Ensure the date field has a default or is
   required.

9. **Deleting a Studio field referenced in automations or views causes
   cascading errors.** Always audit automated actions, record rules, filters,
   and views that reference a field before deleting it. Odoo does not
   automatically clean up all references.

10. **`x_active` is the archive field, NOT `x_studio_active`.**
    The ORM requires the exact field name `x_active` for the archive/unarchive
    mechanism. Studio handles this automatically when enabling the "Active" option
    on a model, but manual field creation must use `x_active`.

11. **Studio cannot add chatter to standard models that lack `mail.thread`.**
    Chatter can be toggled on/off for custom (Studio-created) models. For standard
    Odoo models that do not already inherit `mail.thread`, adding chatter requires
    a custom module.

12. **Approval rules CANNOT be placed on `create`, `write`, or `unlink` methods.**
    The source code explicitly raises `ValidationError` when trying to set approval
    rules on these methods. Use automated actions for those events instead.

13. **Approval rules DO support domain-based conditions.**
    The `domain` field on `studio.approval.rule` allows conditional approvals
    (e.g., "require approval only when `amount_total > 10000`"). The domain is
    evaluated per-record at approval time. This makes conditional approvals possible.

14. **Field names cannot contain double underscores (`__`).**
    Enforced by a `@api.constrains` check on `ir.model.fields`. Using `__` in
    field names raises a validation error.

---

## Workarounds for Common Impossible Items

When a requirement hits one of the limitations above, offer the corresponding
workaround from this table.

| Need | Studio Workaround |
|------|-------------------|
| `@api.constrains` validation | Use an automated action with trigger `on_create_or_write`. Check the condition in Python code and raise `UserError` if violated. Note: this runs after the write, so invalid data is briefly persisted before the error rolls back the transaction. |
| `@api.onchange` behavior | Use the `on_change` trigger in `base.automation`. This fires in the UI before save. It does not execute on programmatic writes or imports — UI-only. |
| Complex computed field with cross-model dependencies | **Option A:** Create a scheduled action that runs frequently (e.g., every 15 minutes) to recompute the field across all affected records. **Option B:** Create an automated action on the dependent model's `on_write` trigger that writes the computed value to the target record. Option B is real-time but requires careful infinite-loop guards. |
| Custom JS widget | Use the closest built-in widget. Common substitutions: `priority` widget instead of custom star rating, `badge` widget for status labels, `progressbar` for percentage displays, `image` widget for binary fields with preview. |
| Website/portal changes | Out of scope for Studio. Requires a custom module with website/portal templates and controllers. Flag immediately and escalate. |
| ORM method override (`create`/`write`/`unlink`) | Use automated actions to hook into create/write/unlink events. The action fires after the original method completes. Cannot prevent or modify the original behavior, only react to it. |
| Custom report format | Duplicate an existing report via Studio (or via Settings > Technical > Reports), then modify the copy. The duplicate inherits the original's QWeb structure and can be edited freely. |
| Conditional field visibility based on security group | Set the `groups` attribute on the field element in the view. This is available through Studio's view editor (field properties panel) or the XML resource editor. Syntax: `groups="module.group_xml_id"`. |
| Multi-company record rule | Create a record rule with domain: `['|', ('company_id', '=', False), ('company_id', 'in', company_ids)]`. This allows records with no company set (shared) and records matching the user's current companies. |
| Sequence / auto-number on creation | Create an automated action with trigger `on_create`. In the Python code block: `record.write({'x_studio_ref': env['ir.sequence'].next_by_code('your.sequence.code')})`. First create the sequence via Settings > Technical > Sequences & Identifiers. |
