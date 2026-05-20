# Automations Reference — Odoo Studio

Covers automated actions (base.automation), server actions (ir.actions.server), and scheduled actions (ir.cron). All patterns target Odoo v16+ unless noted otherwise.

---

## Automated Actions (base.automation)

Automated actions execute logic automatically when a specified event occurs on a model. They combine a trigger (when to run) with a server action (what to do).

### Trigger Types

Each trigger determines when the automation fires. Version availability is noted.

| Trigger              | Value               | Description                                                              | Version |
|----------------------|---------------------|--------------------------------------------------------------------------|---------|
| On Creation          | `on_create`         | Fires when a record is created                                           | v16+    |
| On Update            | `on_write`          | Fires when a record is updated; can restrict to specific trigger fields  | v16+    |
| On Creation & Update | `on_create_or_write` | Fires on both creation and update                                       | v16+    |
| On Deletion          | `on_unlink`         | Fires when a record is deleted                                           | v16+    |
| On UI Change         | `on_change`         | Fires on field change in the UI only, before save (onchange context)     | v16+    |
| Time-based           | `on_time`           | Evaluates periodically based on a date/datetime field or filter domain   | v16+    |
| On Stage Set         | `on_stage_set`      | Fires when the stage changes to a specific value                         | v16+    |
| On Tag Set           | `on_tag_set`        | Fires when a tag is added to the record                                  | v17+    |
| On State Set         | `on_state_set`      | Fires when the state field changes to a specific value                   | v17+    |
| On Priority Set      | `on_priority_set`   | Fires when the priority field changes to a specific value                | v17+    |
| On User Set          | `on_user_set`       | Fires when the user/assignee field changes                               | v17+    |
| On Webhook           | `on_webhook`        | Fires when a POST request hits the generated webhook URL                 | v17+    |

**Key details for `on_write`:** Specify one or more Trigger Fields so the action fires only when those fields change. Without trigger fields, every write triggers the action.

**Key details for `on_time`:** Configure the Trigger Date Field (a date/datetime field on the model) and an optional delay (e.g., 2 days after, 1 hour before). The scheduler evaluates matching records periodically via cron.

**Key details for `on_webhook` (v17+):** Upon creation, Odoo generates a unique webhook URL. External systems POST to this URL to trigger the action. The request body is available in the Python code context.

### Action Types

The action type determines what happens when the trigger fires:

- **Execute Python Code** — Run arbitrary (sandboxed) Python code.
- **Update the Record** — Set specific field values on the triggering record using a mapping.
- **Create Activity** — Schedule an activity (task/to-do) on the record.
- **Send Email** — Send an email using a pre-defined email template (`mail.template`).
- **Send SMS** — Send an SMS using an SMS template.
- **Add Followers** — Add partners as followers of the record.
- **Create Record** — Create a new record on a specified model with mapped field values.
- **Execute Several Actions** — Chain multiple server actions together in sequence.

### Before Update Filters and Domains

For `on_write` and `on_create_or_write` triggers, two optional filter domains exist:

- **Before Update Filter** — A domain that must match the record BEFORE the write occurs. Use to detect transitions (e.g., record was in draft state before the update).
- **After Update Filter** (sometimes called just "Filter") — A domain that must match AFTER the write. Use together with Before Update Filter to detect state transitions.

### Navigation in Studio

- **Via Settings:** Settings > Technical > Automation > Automated Actions
- **Via Studio:** Open Studio on the target model > Automations tab (top bar)

---

## Server Actions (ir.actions.server)

Server actions encapsulate the same action types listed above but can be invoked from multiple sources, not just automated triggers.

### Invocation Sources

- **Automated actions** — An automated action's "what to do" is a server action.
- **Buttons on views** — A `<button>` element in a form view with `type="action"` can reference a server action.
- **Contextual actions** — Appear in the Action dropdown menu on list and form views. Enable by setting `binding_model_id` on the server action.
- **Code** — Call via `env['ir.actions.server'].browse(action_id).run()`.

### Adding a Contextual Action

Set the field `binding_model_id` to the target model. Once set, the action appears in the Action dropdown on list and form views of that model. When triggered from a list view with multiple selected records, `records` contains all selected records.

### Navigation

- **Via Settings:** Settings > Technical > Server Actions
- **Via Studio:** Open Studio on a model > Automations tab > create a new automation (the underlying server action is created automatically)

---

## Scheduled Actions (ir.cron)

Scheduled actions run Python code on a recurring schedule, independent of user interaction.

### Configuration Fields

| Field             | Description                                                                 |
|-------------------|-----------------------------------------------------------------------------|
| Name              | Descriptive name for the scheduled action                                   |
| Model             | The model the code runs against (`model` variable in code)                  |
| Interval Number   | Numeric interval value (e.g., 1, 5, 30)                                    |
| Interval Type     | Unit: `minutes`, `hours`, `days`, `weeks`, `months`                         |
| Number of Calls   | How many times to run. Use `-1` for unlimited (run forever)                 |
| Next Execution    | Date/time of the next scheduled run                                         |
| Priority          | Execution priority (lower number = higher priority, default 5)              |
| Active            | Boolean toggle. Set to `True` to enable                                     |

### Navigation

- **Via Settings:** Settings > Technical > Automation > Scheduled Actions
- **Via Studio:** Create an automated action with `on_time` trigger (creates the underlying cron record)

### Execution Notes

- The `model` variable in the Python code references a browse recordset of the scheduled action's model (equivalent to `env['the.model']`).
- Scheduled actions run as the OdooBot user (superuser) by default. Use `model.with_user(uid)` or `model.with_context(...)` to change execution context.
- If execution raises an unhandled exception, Odoo logs the error and retries on the next scheduled interval.

---

## Python Code Execution Context

When writing Python code in automated actions, server actions, or scheduled actions, the following names are available in the execution sandbox.

### Available Variables and Functions

| Name             | Type / Module                                | Description                                                        |
|------------------|----------------------------------------------|--------------------------------------------------------------------|
| `env`            | `odoo.api.Environment`                       | The ORM environment (equivalent to `self.env`)                     |
| `model`          | Browse recordset                             | The model recordset (mainly for scheduled actions)                 |
| `record`         | Browse record (singleton)                    | The triggering record (automated actions, single-record context)   |
| `records`        | Browse recordset                             | The triggering record(s) (automated actions, multi-record context) |
| `time`           | `time` module                                | Python standard `time` module                                      |
| `datetime`       | `datetime` module                            | Provides `datetime.datetime`, `datetime.date`, `datetime.timedelta`|
| `dateutil`       | `dateutil` module                            | Provides `dateutil.relativedelta.relativedelta` and more           |
| `timezone`       | `pytz.timezone`                              | Construct timezone objects (e.g., `timezone('US/Eastern')`)        |
| `float_compare`  | `odoo.tools.float_compare`                   | Compare floats with precision (returns -1, 0, or 1)               |
| `UserError`      | `odoo.exceptions.UserError`                  | Raise user-facing validation errors                                |
| `Command`        | `odoo.fields.Command`                        | Build One2many/Many2many write commands                            |
| `log`            | function                                     | Log a message: `log(message, level='info')`                        |
| `action`         | dict (set by code)                           | Assign an action dict to return it to the UI (server actions only) |
| `Warning`        | `odoo.exceptions.UserError`                  | Deprecated alias for `UserError`                                   |
| `b64encode`      | `base64.b64encode`                           | Base64 encode bytes (v17+)                                         |
| `b64decode`      | `base64.b64decode`                           | Base64 decode bytes (v17+)                                         |

### NOT Available (Sandbox Restrictions)

The following are blocked by the execution sandbox:

- **`import` statements** — Cannot import `os`, `subprocess`, `requests`, `sys`, or any other module.
- **`open()`** — No file system access.
- **`eval()` / `exec()`** — Dynamic code execution is blocked.
- **`__import__`** — Low-level import function is blocked.
- **Network calls** — No direct HTTP requests (use `env['ir.actions.server']` or Odoo's built-in HTTP utilities if available).

All required utilities (`datetime`, `dateutil`, `time`, `Command`, etc.) are pre-injected. No imports are necessary.

### Compute Field Context (Different from Automation Context)

**Important:** Computed fields created via Studio have a **different** execution context than automations/server actions:

| Available in Compute | Available in Automations |
|---------------------|------------------------|
| `self` (recordset) | `env`, `model` |
| `self.env` | `record`, `records` |
| `datetime`, `time`, `dateutil` | `datetime`, `time`, `dateutil` |
| Python builtins (`len`, `sum`, `min`, `max`, `abs`, `round`) | `Command`, `UserError`, `log`, `action` |
| | `float_compare`, `timezone`, `b64encode`, `b64decode` |

Compute functions do NOT have: `record`, `records`, `Command`, `UserError`, `log`, `action`, or `env` (use `self.env` instead).

### Before/After Update Filters (`on_write`)

Automated actions with `on_write` trigger support two optional filter domains:
- **Before Update Filter** (`filter_pre_domain`): must match BEFORE the write
- **After Update Filter** (`filter_domain`): must match AFTER the write

Together they detect state transitions. Example: trigger only when state changes FROM "draft" TO "confirmed":
- Before filter: `[('state', '=', 'draft')]`
- After filter: `[('state', '=', 'sale')]`

### `on_change` Trigger — Direct Assignment Required

The `on_change` trigger fires in the UI before save. Code must assign values **directly** to the record, NOT via `record.write({...})`:

```python
# CORRECT — direct assignment
record.x_studio_field = 'new_value'

# WRONG — write() tries to persist immediately in on_change context
record.write({'x_studio_field': 'new_value'})
```

---

## Python Code Patterns

Complete, paste-ready patterns for common automation tasks.

### Searching Records

```python
# Search for records matching a domain
partners = env['res.partner'].search([
    ('is_company', '=', True),
    ('country_id.code', '=', 'US'),
])
```

### Creating Records

```python
# Create a new record with related fields
env['project.task'].create({
    'name': 'Follow up: ' + record.name,
    'project_id': record.project_id.id,
    'user_ids': [Command.set([record.user_id.id])],
    'date_deadline': datetime.date.today() + datetime.timedelta(days=7),
})
```

### Writing / Updating Records

```python
# Update a single record
record.write({
    'x_studio_status': 'reviewed',
    'x_studio_review_date': datetime.date.today(),
})

# Update multiple records matching a domain
records_to_update = env['sale.order'].search([
    ('state', '=', 'draft'),
    ('date_order', '<', time.strftime('%Y-%m-%d')),
])
records_to_update.write({'x_studio_is_overdue': True})
```

### Sending Notifications via message_post

```python
# Post a message and notify a partner
record.message_post(
    body='The order has been reviewed and approved.',
    subject='Order Approved',
    partner_ids=[record.partner_id.id],
    message_type='comment',
    subtype_xmlid='mail.mt_comment',
)
```

### Sending Email via Template

```python
# Send email using a mail template
template = env.ref('sale.email_template_edi_sale')
template.send_mail(record.id, force_send=True)
```

### Raising Validation Errors

```python
# Prevent an action with a user-facing error
if record.amount_total <= 0:
    raise UserError('Cannot confirm an order with zero amount.')
```

### Date Operations

```python
# Using datetime and dateutil for date arithmetic
today = datetime.date.today()
next_month = today + dateutil.relativedelta.relativedelta(months=1)
thirty_days_ago = today - datetime.timedelta(days=30)

# Compare a record's date to today
if record.date_deadline and record.date_deadline < today:
    record.write({'x_studio_is_overdue': True})
```

### Working with One2many / Many2many (Command)

```python
# Add a tag (Many2many — link an existing record)
record.write({'tag_ids': [Command.link(tag_id)]})

# Remove a tag (Many2many — unlink without deleting)
record.write({'tag_ids': [Command.unlink(tag_id)]})

# Replace all tags (Many2many — set exact list)
record.write({'tag_ids': [Command.set([tag1_id, tag2_id])]})

# Create a new line item (One2many — inline create)
record.write({'order_line': [Command.create({
    'product_id': product.id,
    'product_uom_qty': 1,
    'price_unit': 100.0,
})]})

# Remove all line items (One2many — clear)
record.write({'order_line': [Command.clear()]})
```

### Using ir.sequence

```python
# Generate a unique sequence number
if not record.x_studio_reference:
    sequence = env['ir.sequence'].next_by_code('custom.sequence.code')
    record.write({'x_studio_reference': sequence})
```

### Returning an Action (Server Actions Only)

```python
# Return an action dict to open a form view
# Only works for server actions triggered from the UI (buttons, contextual actions)
action = {
    'type': 'ir.actions.act_window',
    'name': 'Related Invoice',
    'res_model': 'account.move',
    'res_id': record.invoice_id.id,
    'view_mode': 'form',
    'target': 'current',
}
```

### Infinite Loop Prevention for on_write

```python
# IMPORTANT: Guard against infinite loops when writing to the triggering record
# in an on_write automation. Check the current value before writing.
if record.x_studio_status != 'processed':
    record.write({'x_studio_status': 'processed'})
```

Without the guard, writing to the same field that triggers the automation causes the automation to fire again endlessly.

### Iterating Over Records Safely

```python
# When records contains multiple records, iterate explicitly
for rec in records:
    if rec.state == 'draft' and rec.partner_id:
        rec.message_post(
            body='Reminder: this record is still in draft.',
            partner_ids=[rec.partner_id.id],
            message_type='comment',
            subtype_xmlid='mail.mt_comment',
        )
```

### Accessing Related Records

```python
# Traverse relational fields to access related data
for line in record.order_line:
    if line.product_id.categ_id.name == 'Services':
        line.write({'x_studio_is_service': True})
```

---

## Creating an Automated Action — Step by Step

1. Navigate to **Settings > Technical > Automation > Automated Actions** (or open Studio on the target model and select the **Automations** tab).
2. Click **New**.
3. Set the **Model** (e.g., `sale.order`).
4. Set the **Trigger** (e.g., "When a record is updated").
5. If the trigger is `on_write` or `on_create_or_write`: specify the **Trigger Fields** (e.g., `state`). This limits the automation to fire only when those fields change.
6. Optionally configure a **Before Update Filter** domain (record must match BEFORE the update) and/or an **After Update Filter** domain (record must match AFTER the update). Use both to detect transitions.
7. Select the **Action type** (e.g., "Execute Python Code").
8. Write the Python code in the code editor. Use the available variables (`record`, `env`, `datetime`, etc.).
9. Click **Save**.
10. Test by performing the triggering operation on a record and verifying the expected result.

### Tips

- Start with a `log()` call to verify the automation fires before adding complex logic.
- Use **Before Update Filter** + **After Update Filter** to detect state transitions (e.g., from draft to confirmed).
- For `on_time` triggers, set the **Trigger Date Field** and configure the delay. The scheduler checks matching records periodically.
- For `on_webhook` (v17+), copy the generated URL and configure the external system to POST to it.

---

## Creating a Scheduled Action — Step by Step

1. Navigate to **Settings > Technical > Automation > Scheduled Actions**.
2. Click **New**.
3. Set the **Name** (e.g., "Mark Overdue Sales Orders").
4. Set the **Model** (e.g., `sale.order`). The `model` variable in the code will reference this model.
5. Set the **Interval Number** and **Interval Type** (e.g., `1` `Days` for daily execution).
6. Set **Number of Calls** to `-1` for unlimited execution, or a positive number for a fixed count.
7. Set **Active** to `True` to enable the scheduled action.
8. Write the Python code. Use `model` to reference the target model (equivalent to `env['sale.order']`).
9. Click **Save**.

### Example: Scheduled Action Code

```python
# Mark overdue sale orders (runs daily)
today = datetime.date.today()
overdue_orders = model.search([
    ('state', '=', 'sale'),
    ('x_studio_due_date', '<', today),
    ('x_studio_is_overdue', '=', False),
])
overdue_orders.write({'x_studio_is_overdue': True})
for order in overdue_orders:
    order.message_post(
        body='This order is now overdue.',
        message_type='comment',
        subtype_xmlid='mail.mt_note',
    )
log('Marked %d orders as overdue' % len(overdue_orders))
```

### Tips

- Set the **Next Execution Date** to control when the first run occurs.
- Use **Priority** to control execution order when multiple crons run at the same interval.
- Keep execution time short. Long-running scheduled actions can block other crons. For large datasets, process in batches.
- Use `log()` to record execution details for debugging.

---

## Common Pitfalls

| Pitfall                                      | Solution                                                                                  |
|----------------------------------------------|-------------------------------------------------------------------------------------------|
| Infinite loop on `on_write`                  | Guard writes with a condition check before calling `write()` on the triggering record     |
| `record` is empty in scheduled actions       | Use `model.search([...])` instead; `record`/`records` are only populated for automations  |
| Action not visible in Action menu            | Set `binding_model_id` on the server action to the target model                           |
| `on_change` code not persisting values       | `on_change` runs before save; assign values directly (e.g., `record.x_field = value`)    |
| Using `import` in Python code                | Not allowed; all utilities are pre-injected in the sandbox                                |
| `singleton` error on `record`                | When processing multiple records, iterate with `for rec in records`                       |
| Email not sending                            | Verify the email template exists and the outgoing mail server is configured               |
| Scheduled action not running                 | Check that **Active** is `True`, **Number of Calls** is not `0`, and the cron worker runs |
