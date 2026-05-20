# Report XPath Patterns — Paste-Ready for Studio

All examples below are XML snippets to paste into Studio's XML Resource Editor or into an inherited QWeb view via Settings > Technical > User Interface > Views.

---

## 1. Add a Field to Invoice Header

**Template:** `account.report_invoice_document`
```xml
<xpath expr="//div[@id='informations']" position="inside">
    <div t-if="o.x_studio_project_ref" class="col-auto col-6 mw-100 mb-2">
        <strong>Project Reference:</strong>
        <p t-field="o.x_studio_project_ref" class="m-0"/>
    </div>
</xpath>
```

## 2. Add a Column to Invoice Lines

**Template:** `account.report_invoice_document`

Two XPaths needed — one for the header, one for the body:
```xml
<!-- Column header -->
<xpath expr="//table[@name='invoice_line_table']//thead//th[@name='th_description']" position="after">
    <th name="th_custom_ref" class="text-start">
        <span>Item Ref</span>
    </th>
</xpath>

<!-- Column body -->
<xpath expr="//table[@name='invoice_line_table']//tbody//td[@name='td_description']" position="after">
    <td name="td_custom_ref" class="text-start">
        <span t-field="line.x_studio_item_reference"/>
    </td>
</xpath>
```

## 3. Add a Custom Section Before Invoice Lines

**Template:** `account.report_invoice_document`
```xml
<xpath expr="//table[@name='invoice_line_table']" position="before">
    <div t-if="o.x_studio_special_instructions" class="row mb-3">
        <div class="col-12">
            <strong>Special Instructions:</strong>
            <p t-field="o.x_studio_special_instructions"/>
        </div>
    </div>
</xpath>
```

## 4. Add a Custom Section After Invoice Totals

**Template:** `account.report_invoice_document`
```xml
<xpath expr="//div[@name='comment']" position="before">
    <div t-if="o.x_studio_warranty_info" class="row mt-3">
        <div class="col-12">
            <strong>Warranty Information:</strong>
            <p t-field="o.x_studio_warranty_info"/>
        </div>
    </div>
</xpath>
```

## 5. Conditionally Show/Hide Payment Terms

**Template:** `account.report_invoice_document`
```xml
<!-- Show custom payment terms only for customer invoices -->
<xpath expr="//div[@name='payment_term']" position="replace">
    <div name="payment_term">
        <t t-if="o.move_type == 'out_invoice' and o.x_studio_custom_payment_terms">
            <strong>Payment Terms:</strong>
            <p t-field="o.x_studio_custom_payment_terms"/>
        </t>
        <t t-elif="o.invoice_payment_term_id">
            <strong>Payment Terms:</strong>
            <p t-field="o.invoice_payment_term_id.note"/>
        </t>
    </div>
</xpath>
```

## 6. Add a Field to Sale Order / Quotation Header

**Template:** `sale.report_saleorder_document`
```xml
<xpath expr="//div[@id='informations']" position="inside">
    <div t-if="o.x_studio_delivery_date" class="col-auto col-6 mw-100 mb-2">
        <strong>Expected Delivery:</strong>
        <p t-field="o.x_studio_delivery_date" class="m-0"/>
    </div>
</xpath>
```

## 7. Add a Column to Sale Order Lines

**Template:** `sale.report_saleorder_document`
```xml
<!-- Column header -->
<xpath expr="//table[@name='sale_order_line_table']//thead//th[@name='th_description']" position="after">
    <th name="th_lead_time" class="text-center">
        <span>Lead Time</span>
    </th>
</xpath>

<!-- Column body (loop variable is typically 'line') -->
<xpath expr="//table[@name='sale_order_line_table']//tbody//td[@name='td_description']" position="after">
    <td name="td_lead_time" class="text-center">
        <span t-esc="'%d days' % (line.x_studio_lead_time or 0)"/>
    </td>
</xpath>
```

## 8. Add Custom Field to Delivery Slip Header

**Template:** `stock.report_delivery_document`
```xml
<xpath expr="//div[@name='div_origin']" position="after">
    <div t-if="o.x_studio_carrier_ref" class="col-auto col-6 mw-100 mb-2" name="div_carrier_ref">
        <strong>Carrier Reference:</strong>
        <p t-esc="o.x_studio_carrier_ref" class="m-0"/>
    </div>
</xpath>
```

## 9. Add Lot/Serial Numbers to Delivery Slip Lines

**Template:** `stock.report_delivery_document`
```xml
<!-- Add lot info next to product name in delivery lines -->
<xpath expr="//table[@name='stock_move_line_table']//td[@name='td_sm_product_name']" position="inside">
    <t t-if="ml.lot_id">
        <br/>
        <small class="text-muted">
            Lot/SN: <span t-field="ml.lot_id.name"/>
        </small>
    </t>
</xpath>
```

## 10. Add a Company Stamp / Signature Image

**Template:** Any report (example uses `account.report_invoice_document`)
```xml
<xpath expr="//div[@name='comment']" position="after">
    <div class="row mt-4">
        <div class="col-6">
            <!-- Empty left side -->
        </div>
        <div class="col-6 text-center">
            <t t-if="o.company_id.x_studio_stamp_image">
                <img t-att-src="image_data_uri(o.company_id.x_studio_stamp_image)" 
                     style="max-height: 120px;" alt="Company Stamp"/>
            </t>
            <t t-if="o.company_id.x_studio_signature_image">
                <br/>
                <img t-att-src="image_data_uri(o.company_id.x_studio_signature_image)" 
                     style="max-height: 80px;" alt="Authorized Signature"/>
            </t>
            <p class="mt-2"><strong>Authorized Signatory</strong></p>
        </div>
    </div>
</xpath>
```

## 11. Add a QR Code / Barcode

**Template:** Any report (example uses `account.report_invoice_document`)
```xml
<xpath expr="//div[@name='comment']" position="after">
    <div t-if="o.name" class="text-center mt-3">
        <img t-att-src="'/report/barcode/?barcode_type=QR&amp;value=%s&amp;width=150&amp;height=150' % o.name"
             style="max-height: 150px;" alt="QR Code"/>
        <p class="small text-muted">Scan to verify document</p>
    </div>
</xpath>
```

## 12. Add Terms and Conditions Footer

**Template:** Any report
```xml
<xpath expr="//div[@name='comment']" position="after">
    <div class="row mt-4" style="font-size: 9px; border-top: 1px solid #dee2e6; padding-top: 8px;">
        <div class="col-12">
            <t t-if="o.company_id.x_studio_terms_and_conditions">
                <strong>Terms &amp; Conditions:</strong>
                <div t-out="o.company_id.x_studio_terms_and_conditions"/>
            </t>
        </div>
    </div>
</xpath>
```

## 13. Modify Purchase Order — Add Vendor Reference

**Template:** `purchase.report_purchaseorder_document`
```xml
<xpath expr="//div[@id='informations']" position="inside">
    <div t-if="o.x_studio_vendor_project_ref" class="col-auto col-6 mw-100 mb-2">
        <strong>Vendor Project Ref:</strong>
        <p t-field="o.x_studio_vendor_project_ref" class="m-0"/>
    </div>
</xpath>
```

## 14. Hide a Section Conditionally

**Template:** `account.report_invoice_document`
```xml
<!-- Hide the fiscal position section for non-EU invoices -->
<xpath expr="//div[@name='fiscal_position_remark']" position="attributes">
    <attribute name="t-if">o.fiscal_position_id and o.fiscal_position_id.note</attribute>
</xpath>
```

## Tips for Report XPath

- **Always verify the original template** structure first: Settings > Technical > User Interface > Views > search by XML ID
- **Loop variable names** differ by report: invoices use `line`, sale orders use `line`, delivery slips use `ml` (move line) or `move`
- **Use `t-if`** to handle empty/null fields — prevents blank spaces in the report
- **For monetary fields**: `<span t-field="line.price_subtotal" t-options="{'widget': 'monetary', 'display_currency': o.currency_id}"/>`
- **For date fields**: `<span t-field="o.date_order" t-options="{'format': 'dd/MM/yyyy'}"/>`
- **Use `t-esc`** for computed values: `<span t-esc="'%.2f%%' % ((line.x_studio_margin / line.price_subtotal * 100) if line.price_subtotal else 0)"/>`
- **Test with multiple records** — multi-page reports may render XPath targets multiple times
