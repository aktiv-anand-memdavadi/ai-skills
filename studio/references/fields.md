# Fields in Odoo Studio

## Supported Field Types

| Type | Technical | Notes |
|------|-----------|-------|
| Text (Char) | Char | Single-line text, max length configurable |
| Multiline Text | Text | Multi-line text, no length limit |
| Rich Text | Html | HTML editor with formatting toolbar |
| Integer | Integer | Whole numbers |
| Decimal | Float | Decimal numbers, configurable precision (digits) |
| Monetary | Monetary | Currency-aware, requires a currency field on the model |
| Boolean | Boolean | True/False checkbox |
| Date | Date | Date only (no time) |
| Date & Time | Datetime | Date + time, stored in UTC |
| Selection | Selection | Dropdown list of predefined options |
| Binary | Binary | File upload (attachment) or image |
| Many2one | Many2one | Link to a single record of another model |
| One2many | One2many | List of related records (requires inverse Many2one) |
| Many2many | Many2many | Link to multiple records of another model |

## Creating Fields in Studio

### Navigation
Open Studio on the target model > click "Add a field" in the form view sidebar, or:
Settings > Technical > Database Structure > Models > select model > Fields tab > Add a line

### Field Naming
- All Studio fields are automatically prefixed with `x_studio_` (e.g., `x_studio_margin_percent`)
- Maximum field name length: 63 characters (including prefix — 54 chars remain for the descriptive part)
- Use lowercase, underscores, no spaces
- Field names **cannot contain double underscores** (`__`) — enforced by a constrains check
- Exception: the archive field uses `x_active` (not `x_studio_active`) — the ORM requires this exact name

### Auto-Created Companion Fields
- **Binary fields:** Studio automatically creates an invisible Char field (`<field>_filename`) to store the uploaded filename
- **Monetary fields:** Studio automatically creates `x_studio_currency_id` (Many2one → res.currency) with per-company defaults if no currency field exists on the model
- **One2many fields:** If no inverse Many2one exists on the target model, Studio auto-creates a "lines" model (`x_<model>_line_<uuid>`) with `x_name`, `x_studio_sequence`, and the inverse Many2one

### Field Options

| Option | Description |
|--------|-------------|
| Required | Field must have a value; set via the "Required" toggle |
| Readonly | Field cannot be edited by users; combine with automation to set values |
| Invisible | Field is hidden from the view (still exists on the model) |
| Copied | Field value is copied when duplicating a record |
| Tracking | Changes to this field are logged in the chatter (model must inherit mail.thread) |
| Default Value | Set via Settings > Technical > Default Values, or in field properties |
| Groups | Restrict field visibility to specific security groups |
| Tooltip | Help text shown on hover |

## Computed Fields

### How to Create
Settings > Technical > Database Structure > Models > select model > Fields tab > select/create field > set the Dependencies and Compute fields.

Or via Studio: add a field, then edit its properties to add a compute function.

### Compute Function Format
```python
for record in self:
    record['x_studio_field_name'] = record.amount_total * 0.1
```

### Available Objects in Compute Context
- `self` — recordset of the model
- `self.env` — the Odoo environment
- Standard Python builtins (len, sum, min, max, abs, round, etc.)
- `datetime` module
- `time` module
- `dateutil` module

### Stored vs Non-Stored

| | Stored | Non-Stored |
|---|--------|------------|
| Saved in database | Yes | No |
| Searchable/filterable | Yes | No |
| Recomputation | Only on self-write | On every read |
| @api.depends | Not available in Studio | Not available in Studio |

**Key limitation:** Studio cannot set `@api.depends`. A stored computed field only recomputes when the record itself is written to. If the field depends on a related model's data (e.g., sum of order lines), the value goes stale when the related records change but the parent record is not written.

**Workaround:** Use an automated action on the related model's `on_write` to trigger a write on the parent record, forcing recomputation.

### Common Compute Patterns
```python
# Sum of One2many lines
for record in self:
    record['x_studio_total_qty'] = sum(line.product_uom_qty for line in record.order_line)

# Count of related records
for record in self:
    record['x_studio_task_count'] = len(record.task_ids)

# Conditional text
for record in self:
    if record.amount_total > 10000:
        record['x_studio_tier'] = 'premium'
    elif record.amount_total > 1000:
        record['x_studio_tier'] = 'standard'
    else:
        record['x_studio_tier'] = 'basic'

# Days until deadline
for record in self:
    if record.date_deadline:
        delta = record.date_deadline - datetime.date.today()
        record['x_studio_days_remaining'] = delta.days
    else:
        record['x_studio_days_remaining'] = 0
```

## Related Fields

Create a field that follows a Many2one chain to display data from a linked model.

### How to Create
Studio > Add Field > Related Field > select the relation chain (e.g., partner_id > phone)

### Common Use Cases
- Display partner phone/email on a sale order
- Show product category on an invoice line
- Display warehouse name on a stock move

### Behavior
- Related fields are essentially shortcuts; they read from the related record
- Can be stored (for searchability) or non-stored
- Read-only by default — writing to a stored related field updates the source record

## Relational Fields Deep Dive

### Many2one
- Links to a single record of another model
- Creates a dropdown selection in the view
- **Domain filtering:** restrict selectable records with a domain expression
  - Example: `[('is_company', '=', True)]` — only show companies
  - Example: `[('company_id', '=', company_id)]` — filter by current company
- **Options:** no_create (disable quick create), no_open (disable link to record)
- **Widget alternatives:** many2one_avatar, many2one_avatar_user, many2one_avatar_employee

### Many2many
- Links to multiple records of another model
- Creates a tag list or multi-select in the view
- **Relation table:** auto-named `x_model1_model2_rel` — be aware of name collisions if two M2M fields link the same two models
- **Widget alternatives:** many2many_tags (color tags), many2many_checkboxes, many2many_binary (for attachments)

### One2many
- Displays a list of related records inside the form view
- **Requires an inverse Many2one** on the target model pointing back to the current model
- If no inverse exists, Studio creates an auto-generated "lines" model (x_studio_related_model_line)
- **Common pattern:** create a Many2one on the child model first, then add the One2many on the parent model referencing it
- **Inline editing:** One2many fields can be edited inline (editable tree/list)

## Selection Fields

### Adding Options
In Studio: click the field > Properties > add options with label and value pairs.

### Technical Values
- Options are stored as a list of (value, label) tuples
- Values should be lowercase, no spaces (use underscores)
- Studio cannot add options to existing non-Studio selection fields — this requires a custom module

### Common Pattern: Status/Stage Field
Create a Selection field with values like draft, confirmed, done, cancelled. Combine with a statusbar widget in the form view to display as a progress bar.

## Binary Fields (Files and Images)

### File Upload
- Default widget: file upload button
- Stores the file as base64 in the database
- For large files, consider using ir.attachment instead

### Image Fields
- Use widget="image" to display as an image
- Set max_width and max_height in field definition for automatic resizing
- Widget alternatives: image, image_url
- For product images, use the existing image_1920/image_128 fields pattern
