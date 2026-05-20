# View Modifications in Odoo Studio

## Form View Modifications

### Adding Fields
- Drag-and-drop in Studio's form editor
- Fields are added inside `<group>` elements or directly in the form
- Studio generates XPath: `position="before"`, `position="after"`, or `position="inside"` relative to existing elements

### Groups and Notebooks
- **Group (`<group>`):** Container that arranges fields in columns (default 2 columns)
- **Notebook (`<notebook>`):** Tabbed container with pages
- **Adding a new tab:** Studio > click "Add a page" on the notebook, or XPath inside the notebook
- **Two-column layout:** Wrap fields in two `<group>` elements inside a parent `<group>`

### Invisible / Readonly Conditions
Set via field properties in Studio or via XPath attributes:
```xml
<!-- Make field invisible when state is draft -->
<xpath expr="//field[@name='x_studio_field']" position="attributes">
    <attribute name="invisible">state == 'draft'</attribute>
</xpath>

<!-- Make field readonly when state is not draft -->
<xpath expr="//field[@name='x_studio_field']" position="attributes">
    <attribute name="readonly">state != 'draft'</attribute>
</xpath>
```

Note: In v17+, invisible/readonly use Python-like domain expressions directly. In v16, they use `attrs` with domain format:
```xml
<!-- v16 syntax -->
<attribute name="attrs">{'invisible': [('state', '=', 'draft')]}</attribute>

<!-- v17+ syntax -->
<attribute name="invisible">state == 'draft'</attribute>
```

### Stat Buttons
Studio creates stat buttons automatically when adding a count field + action:
1. Create a computed Integer field (e.g., `x_studio_task_count`) that counts related records
2. Create an action (ir.actions.act_window) to open the related records
3. Studio adds a button in the `<div class="oe_button_box">` area

Manual XPath pattern:
```xml
<xpath expr="//div[hasclass('oe_button_box')]" position="inside">
    <button class="oe_stat_button" type="action" name="%(action_xmlid)d" icon="fa-tasks">
        <field string="Tasks" name="x_studio_task_count" widget="statinfo"/>
    </button>
</xpath>
```

### Chatter (Mail Thread)
- Enable on custom models by adding `mail.thread` to the model's `_inherit` list
- Studio can enable this when creating a new model
- For existing models without chatter: requires custom module to add the mixin
- Chatter displays messages, activities, and followers below the form

### Statusbar
- Add a Selection or Many2one field for stages
- Set widget="statusbar" on the field
- For clickable status transitions: set `statusbar_visible` attribute with comma-separated values
```xml
<field name="x_studio_stage" widget="statusbar" statusbar_visible="draft,confirmed,done"/>
```

### Common Widgets for Form Views

| Widget | Field Type | Description |
|--------|-----------|-------------|
| statusbar | Selection/M2O | Progress bar at top of form |
| many2one_avatar_user | Many2one(res.users) | User avatar with dropdown |
| priority | Selection | Star rating (0-3) |
| image | Binary | Image display |
| html | Html | Rich text editor |
| monetary | Monetary | Currency-formatted number |
| percentage | Float | Display as percentage |
| phone | Char | Clickable phone number |
| email | Char | Clickable email link |
| url | Char | Clickable URL link |
| color | Integer | Color picker |
| handle | Integer | Drag handle for reordering (sequence) |
| many2many_tags | Many2many | Color-coded tags |
| many2many_checkboxes | Many2many | Checkbox list |
| radio | Selection | Radio buttons instead of dropdown |
| progressbar | Float/Integer | Progress bar |
| badge | Selection | Colored badge |

## List / Tree View Modifications

### Adding / Removing Columns
- Studio: open list view > drag fields to add, click X to remove
- XPath: add `<field>` elements inside `<tree>`

### Aggregates (Sum / Average)
```xml
<!-- Show sum at bottom of column -->
<field name="amount_total" sum="Total"/>

<!-- Show average -->
<field name="x_studio_score" avg="Average Score"/>
```

### Editable List
Set the `editable` attribute on the tree view:
- `editable="bottom"` — new rows appear at the bottom
- `editable="top"` — new rows appear at the top
- Omit for non-inline editing (opens form view)

### Handle Widget (Drag Reorder)
Add an Integer field (e.g., `x_studio_sequence`) with widget="handle":
```xml
<field name="x_studio_sequence" widget="handle"/>
```
Records can then be drag-reordered in the list.

### Optional Columns
```xml
<!-- Column hidden by default, user can toggle visibility -->
<field name="x_studio_internal_note" column_invisible="True" optional="show"/>
```

## Kanban View Modifications

### Card Layout
- Studio provides a kanban card editor
- Cards use a structure: optional `<aside>` (image) + `<main>` (content)
- Key fields to display: title, description, tags, assigned user, priority

### Grouped Kanban
- Group by a Selection or Many2one field (e.g., stage_id)
- For group_expand (show empty columns): requires Python `_group_expand_states` method — not possible via Studio alone for custom fields

### Kanban Elements

| Element | Implementation |
|---------|---------------|
| Color picker | `<field name="color" widget="color_picker"/>` |
| Priority stars | `<field name="priority" widget="priority"/>` |
| Kanban state | `<field name="kanban_state" widget="state_selection"/>` |
| User avatar | `<field name="user_id" widget="many2one_avatar_user"/>` |
| Tags | `<field name="tag_ids" widget="many2many_tags" options="{'color_field': 'color'}"/>` |
| Progress bar | `<field name="progress" widget="progressbar"/>` |
| Cover image | Set `cover_image` kanban option |

## Search View Modifications

### Adding Search Fields
```xml
<field name="x_studio_custom_field" string="Search by Custom Field"/>
```

### Adding Filters
```xml
<!-- Predefined filter -->
<filter name="filter_active" string="Active" domain="[('active', '=', True)]"/>

<!-- Date filter -->
<filter name="filter_this_month" string="This Month" date="date_order"/>

<!-- Group by -->
<filter name="group_by_stage" string="Stage" context="{'group_by': 'x_studio_stage'}"/>
```

### Adding Separator
```xml
<separator/>
```

Separators visually group filters in the search dropdown.

## Other View Types

### Calendar View
- Requires: `date_start` field, optionally `date_stop` (for duration), `color` field
- Studio can create calendar views for models with date fields
```xml
<calendar date_start="date_start" date_stop="date_stop" color="user_id">
    <field name="name"/>
    <field name="partner_id"/>
</calendar>
```

### Pivot / Graph View
- **Pivot:** interactive table for data analysis; define measures (numeric fields), row groupings, column groupings
- **Graph:** bar/line/pie chart; define measures and groupings
- Studio can add these views and configure default measures
```xml
<pivot>
    <field name="stage_id" type="row"/>
    <field name="user_id" type="col"/>
    <field name="amount_total" type="measure"/>
</pivot>
```

### Map View (v18)
- Requires a Many2one field to `res.partner` with address data
- Studio can enable map view in v18

### Gantt View (v17+)
- Requires `date_start` and `date_stop` fields
- Available in Studio from v17+ (Enterprise only)

### Activity View
- Requires the model to inherit `mail.activity.mixin`
- Displays scheduled activities in a matrix format
- Studio can enable this when the mixin is present

## XPath Patterns for View Modifications

### Studio-Generated Inherited Views
Studio creates inherited views named "Odoo Studio: {model} {view_type} customization" with priority 99.

### Common XPath Targets
```xml
<!-- Target a specific field -->
<xpath expr="//field[@name='partner_id']" position="after">
    <field name="x_studio_custom_field"/>
</xpath>

<!-- Target a group -->
<xpath expr="//group[@name='sale_header']" position="inside">
    <field name="x_studio_custom_field"/>
</xpath>

<!-- Target a notebook page -->
<xpath expr="//page[@name='other_information']" position="after">
    <page string="Custom Tab" name="x_studio_custom_tab">
        <group>
            <field name="x_studio_field_1"/>
            <field name="x_studio_field_2"/>
        </group>
    </page>
</xpath>

<!-- Target a button -->
<xpath expr="//button[@name='action_confirm']" position="before">
    <button name="%(x_studio_custom_action)d" string="Custom Action" type="action" class="btn-secondary"/>
</xpath>

<!-- Target the button box -->
<xpath expr="//div[hasclass('oe_button_box')]" position="inside">
    <button class="oe_stat_button" type="action" name="%(action_id)d" icon="fa-list">
        <field string="Count" name="x_studio_count_field" widget="statinfo"/>
    </button>
</xpath>
```

### Subview XPath (One2many Embedded Views)
To modify the inline tree view inside a One2many field:
```xml
<!-- Target a field inside the One2many's embedded tree view -->
<xpath expr="//field[@name='order_line']/tree/field[@name='product_id']" position="after">
    <field name="x_studio_custom_line_field"/>
</xpath>
```

## Important Technical Details

- **Studio view priority:** Defaults to 99, or `max(children_priorities) * 10` if children have higher priorities. This ensures Studio customizations apply last.
- **Chatter:** Studio can add chatter only to **custom** (Studio-created) models. Standard models that don't already inherit `mail.thread` cannot have chatter added via Studio.
- **Kanban group_expand:** For Studio-created stage fields (`x_studio_stage_id`), `group_expand=True` is auto-set. Custom Selection fields do NOT get `group_expand` automatically.
- **Blacklisted templates:** Studio blocks editing these base templates: `web.html_container`, `web.report_layout`, all `web.external_layout_*` variants (standard, striped, boxed, bold, folder, wave, bubble), `web.internal_layout`, `web.basic_layout`, `web.minimal_layout`.
- **View normalization (v18):** After every edit, Studio normalizes the view by diffing before/after states and generating compact XPaths — reduces view fragmentation.

## Tips

- Always check the original view structure first: Settings > Technical > User Interface > Views > search by model
- Use named elements (`name` attribute) for stable XPath targets — positional indices (e.g., `//group[2]`) break when views change
- Studio view modifications have priority 99 and apply after other inherited views
- Test view changes with different record states (draft, confirmed, done) to verify invisible/readonly conditions
- For complex view restructuring, consider using Studio's XML resource editor (v17+) instead of the visual editor
