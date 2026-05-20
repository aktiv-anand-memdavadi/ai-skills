# QWeb Report Modifications in Odoo Studio

## Report Architecture

### How Reports Work
- `ir.actions.report` record defines the report: model, QWeb template, output type (PDF/HTML)
- Main QWeb template renders the document content
- Layout templates: `web.external_layout` (with company header/footer), `web.internal_layout` (minimal)
- `t-call` mechanism composes templates together
- Reports receive these variables: `docs` (recordset), `doc_ids` (list of IDs), `doc_model` (model name), `o` (current record in the foreach loop)

### How Studio Modifies Reports
- Studio creates inherited QWeb views with XPath to modify original templates
- Inherited views are named "Odoo Studio: {view_name} customization"
- Studio provides both a WYSIWYG editor and an XML resource editor
- The XML resource editor (v17+) allows direct XML/XPath editing in the Studio interface
- In v16: complex modifications require Settings > Technical > User Interface > Views to edit the inherited view XML directly
- Studio inherited views have priority 99 by default — they apply after other inherited views

## Common Report Template Keys

| Report | Template XML ID | Model |
|--------|----------------|-------|
| Invoice / Credit Note | `account.report_invoice_document` | account.move |
| Sale Order / Quotation | `sale.report_saleorder_document` | sale.order |
| Purchase Order / RFQ | `purchase.report_purchaseorder_document` | purchase.order |
| Delivery Slip | `stock.report_delivery_document` | stock.picking |
| Picking Operations | `stock.report_picking` | stock.picking |
| Payment Receipt | `account.report_payment_receipt_document` | account.payment |
| Manufacturing Order | `mrp.report_mrporder` | mrp.production |

### Finding a Report's Template
Settings > Technical > Actions > Reports > search by name > note the "QWeb Template" field (this is the XML ID).

To view the template XML: Settings > Technical > User Interface > Views > search by the XML ID.

## XPath Syntax for Reports

### Basic XPath Expressions
```xml
<!-- Target by id attribute -->
<xpath expr="//div[@id='informations']" position="after">
    <div>New content</div>
</xpath>

<!-- Target by name attribute -->
<xpath expr="//table[@name='invoice_line_table']" position="inside">
    <t>Content inside table</t>
</xpath>

<!-- Target a specific field -->
<xpath expr="//span[@t-field='o.payment_reference']" position="replace">
    <span t-field="o.x_studio_custom_ref"/>
</xpath>

<!-- Target by CSS class -->
<xpath expr="//div[hasclass('page')]" position="inside">
    <div>Added at end of page</div>
</xpath>

<!-- Target nth element -->
<xpath expr="(//th)[3]" position="after">
    <th>New Column</th>
</xpath>
```

### Position Values

| Position | Effect |
|----------|--------|
| `before` | Insert before the targeted element |
| `after` | Insert after the targeted element |
| `inside` | Insert as last child inside the targeted element |
| `replace` | Replace the targeted element entirely |
| `attributes` | Modify attributes of the targeted element |

### Modifying Attributes
```xml
<!-- Change CSS class -->
<xpath expr="//div[@id='informations']" position="attributes">
    <attribute name="class">row mt-3 mb-3</attribute>
</xpath>

<!-- Add conditional visibility -->
<xpath expr="//span[@t-field='o.payment_reference']" position="attributes">
    <attribute name="t-if">o.payment_reference</attribute>
</xpath>
```

## Common Report Modification Patterns

### Adding a Field to Document Header
```xml
<xpath expr="//div[@id='informations']" position="inside">
    <div t-if="o.x_studio_project_ref" class="col-auto col-6 mw-100 mb-2">
        <strong>Project Reference:</strong>
        <p t-field="o.x_studio_project_ref" class="m-0"/>
    </div>
</xpath>
```

### Adding a Column to a Line Table
Requires TWO XPaths — one for the header (th) and one for the body (td):
```xml
<!-- Header -->
<xpath expr="//table[@name='invoice_line_table']//thead//th[@name='th_description']" position="after">
    <th name="th_custom" class="text-end">
        <span>Custom Column</span>
    </th>
</xpath>

<!-- Body -->
<xpath expr="//table[@name='invoice_line_table']//tbody//td[@name='td_description']" position="after">
    <td name="td_custom" class="text-end">
        <span t-field="line.x_studio_custom_field"/>
    </td>
</xpath>
```

**Note:** The loop variable name differs by report. Check the original template:
- Invoice lines: `line`
- Sale order lines: `line`
- Delivery slip lines: `ml` (move line) or `move`

### Adding a Section Before/After Lines
```xml
<xpath expr="//table[@name='invoice_line_table']" position="before">
    <div t-if="o.x_studio_special_notes" class="row mb-3">
        <div class="col-12">
            <strong>Special Notes:</strong>
            <p t-field="o.x_studio_special_notes"/>
        </div>
    </div>
</xpath>
```

### Conditional Content
```xml
<!-- Show only for customer invoices -->
<xpath expr="//div[@name='comment']" position="after">
    <div t-if="o.move_type == 'out_invoice'">
        <p>This appears only on customer invoices.</p>
    </div>
</xpath>

<!-- Show only when field has a value -->
<xpath expr="//div[@id='informations']" position="inside">
    <div t-if="o.x_studio_po_number" class="col-auto col-6 mw-100 mb-2">
        <strong>PO Number:</strong>
        <p t-field="o.x_studio_po_number" class="m-0"/>
    </div>
</xpath>
```

### Replacing Content Entirely
```xml
<xpath expr="//div[@name='payment_term']" position="replace">
    <div name="payment_term">
        <strong>Payment Terms:</strong>
        <span t-field="o.x_studio_custom_payment_terms"/>
    </div>
</xpath>
```

### Adding an Image (Stamp / Signature)
```xml
<xpath expr="//div[@name='comment']" position="after">
    <div t-if="o.company_id.x_studio_stamp_image" class="text-center mt-4">
        <img t-att-src="image_data_uri(o.company_id.x_studio_stamp_image)"
             style="max-height: 120px;" alt="Company Stamp"/>
    </div>
</xpath>
```

### Adding a QR Code / Barcode
```xml
<xpath expr="//div[@name='comment']" position="after">
    <div t-if="o.name" class="text-center mt-3">
        <img t-att-src="'/report/barcode/?barcode_type=QR&amp;value=%s&amp;width=150&amp;height=150' % o.name"
             style="max-height: 150px;" alt="QR Code"/>
    </div>
</xpath>
```

## QWeb Directives Reference

| Directive | Purpose | Example |
|-----------|---------|---------|
| `t-field` | Render field with proper formatting | `<span t-field="o.name"/>` |
| `t-esc` | Output escaped text (no formatting) | `<span t-esc="o.name"/>` |
| `t-out` | Output raw HTML (v16+, replaces t-raw) | `<div t-out="o.x_studio_html_field"/>` |
| `t-if` | Conditional rendering | `<div t-if="o.amount_total > 1000">` |
| `t-elif` / `t-else` | Else conditions | `<div t-elif="o.amount_total > 500">` |
| `t-foreach` / `t-as` | Loop over records | `<t t-foreach="o.order_line" t-as="line">` |
| `t-set` | Set a variable | `<t t-set="total" t-value="sum(l.price_total for l in o.order_line)"/>` |
| `t-att-` | Dynamic attribute | `<div t-att-class="'text-danger' if o.amount_residual > 0 else ''"/>` |
| `t-call` | Include another template | `<t t-call="web.external_layout">` |
| `t-options` | Field formatting options | `<span t-field="o.amount_total" t-options="{'widget': 'monetary'}"/>` |

## t-field Formatting Options

### Monetary (with currency)
```xml
<span t-field="o.amount_total" t-options="{'widget': 'monetary', 'display_currency': o.currency_id}"/>
```

### Date Formatting
```xml
<span t-field="o.date_order" t-options="{'format': 'dd/MM/yyyy'}"/>
```

### Float Precision
```xml
<span t-field="line.quantity" t-options="{'precision': 2}"/>
```

### Duration
```xml
<span t-field="o.x_studio_duration" t-options="{'widget': 'duration', 'unit': 'hour'}"/>
```

### Image (with size limit)
```xml
<span t-field="o.x_studio_image" t-options="{'widget': 'image', 'style': 'max-height: 100px;'}"/>
```

### Contact Widget (for res.partner)
```xml
<div t-field="o.partner_id"
     t-options="{&quot;widget&quot;: &quot;contact&quot;, &quot;fields&quot;: [&quot;address&quot;, &quot;phone&quot;, &quot;email&quot;]}"/>
```

## Studio Visual Editor vs XML Resource Editor

### When to Use the Visual Editor
- Adding/removing simple text or fields
- Rearranging existing sections
- Basic formatting changes
- Quick single-field additions

### When to Use the XML Resource Editor
- Adding columns to tables (matching th + td)
- Complex conditional logic with `t-if`
- Loops (`t-foreach`)
- Computing values with `t-set`
- Any modification requiring precise XPath targeting
- Multi-element modifications in a single operation

### Accessing the XML Resource Editor
- **v17+:** Studio > open report > click the code icon (</>)
- **v16:** Settings > Technical > User Interface > Views > search for the inherited view by name ("Odoo Studio: ... customization") > Architecture tab

## Inherited View Pattern

The full XML structure of a Studio report customization:
```xml
<template id="x_studio_report_custom" inherit_id="account.report_invoice_document">
    <xpath expr="//div[@id='informations']" position="inside">
        <div t-if="o.x_studio_custom_field" class="col-auto col-6 mw-100 mb-2">
            <strong>Custom Label:</strong>
            <p t-field="o.x_studio_custom_field" class="m-0"/>
        </div>
    </xpath>
</template>
```

Multiple XPath operations can be placed within a single `<template>` element.

## Tips

- **Always check the original template** structure first: Settings > Technical > User Interface > Views > search by XML ID
- **Use `hasclass()`** in XPath for class-based targeting: `//div[hasclass('page')]`
- **Count existing columns** when adding table columns to maintain alignment
- **Use `t-if`** to guard against empty/null fields — prevents blank spaces
- **For monetary fields**, always specify `display_currency`
- **Test with multiple records** — XPath targets may appear multiple times in multi-page reports
- **Studio inherited views** have priority 99 — they apply after other module inherited views
- **XPath breakage risk:** if a module upgrade changes the base template structure, XPath expressions targeting removed/renamed elements will silently fail. Use `name` attributes for targeting when available — they are more stable than positional or class-based selectors.
- **Debugging:** if an XPath doesn't seem to apply, check the view priority and whether another inherited view with higher priority is also modifying the same element
