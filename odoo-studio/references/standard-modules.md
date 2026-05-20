# Standard Odoo Module Models — Quick Reference

## Sales

| Model | Description | Key Fields |
|-------|-------------|------------|
| sale.order | Sales Order / Quotation | name, partner_id, date_order, state, amount_total, order_line, user_id, team_id, company_id, pricelist_id |
| sale.order.line | Sales Order Line | order_id, product_id, product_uom_qty, price_unit, price_subtotal, discount, tax_id, name |
| sale.order.template | Quotation Template | name, sale_order_template_line_ids, note |

**Reports:** `sale.report_saleorder_document` (Quotation / Sale Order)

**Common Automations:** Auto-confirm quotation, send email on confirmation, calculate custom totals, auto-assign salesperson.

## Accounting / Invoicing

| Model | Description | Key Fields |
|-------|-------------|------------|
| account.move | Invoice / Bill / Journal Entry | name, partner_id, move_type, state, date, invoice_date, amount_total, amount_residual, invoice_line_ids, journal_id, company_id, currency_id, payment_state |
| account.move.line | Invoice / Journal Entry Line | move_id, product_id, quantity, price_unit, price_subtotal, account_id, tax_ids, name, analytic_distribution |
| account.payment | Payment | partner_id, amount, payment_type, date, journal_id, state, ref, payment_method_id |
| account.journal | Journal | name, type, code, company_id |
| account.account | Chart of Account | name, code, account_type, company_id |
| account.tax | Tax | name, amount, type_tax_use, amount_type |

**move_type values:** out_invoice (Customer Invoice), out_refund (Credit Note), in_invoice (Vendor Bill), in_refund (Vendor Credit Note), entry (Journal Entry)

**Reports:** `account.report_invoice_document` (Invoice), `account.report_payment_receipt_document` (Payment Receipt)

## Inventory / Warehouse

| Model | Description | Key Fields |
|-------|-------------|------------|
| stock.picking | Transfer / Delivery / Receipt | name, partner_id, picking_type_id, state, scheduled_date, date_done, origin, move_ids, location_id, location_dest_id |
| stock.move | Stock Move | product_id, product_uom_qty, quantity, picking_id, location_id, location_dest_id, state |
| stock.move.line | Detailed Stock Move | move_id, product_id, quantity, lot_id, package_id, location_id, location_dest_id |
| stock.lot | Lot / Serial Number | name, product_id, company_id |
| stock.warehouse | Warehouse | name, code, company_id, lot_stock_id |
| stock.location | Stock Location | name, usage, company_id, complete_name |
| stock.quant | Stock On Hand | product_id, location_id, quantity, lot_id, reserved_quantity |

**picking state values:** draft, waiting, confirmed, assigned (Ready), done, cancel

**Reports:** `stock.report_delivery_document` (Delivery Slip), `stock.report_picking` (Picking Operations)

## Purchase

| Model | Description | Key Fields |
|-------|-------------|------------|
| purchase.order | Purchase Order / RFQ | name, partner_id, date_order, state, amount_total, order_line, user_id, company_id, currency_id |
| purchase.order.line | Purchase Order Line | order_id, product_id, product_qty, price_unit, price_subtotal, taxes_id, date_planned, name |

**state values:** draft (RFQ), sent, purchase (Purchase Order), done (Locked), cancel

**Reports:** `purchase.report_purchaseorder_document` (Purchase Order / RFQ)

## CRM

| Model | Description | Key Fields |
|-------|-------------|------------|
| crm.lead | Lead / Opportunity | name, partner_id, user_id, team_id, stage_id, expected_revenue, probability, date_deadline, type, email_from, phone |
| crm.team | Sales Team | name, user_id, member_ids, company_id |
| crm.stage | CRM Stage | name, sequence, is_won, team_id |

**type values:** lead, opportunity

## Project

| Model | Description | Key Fields |
|-------|-------------|------------|
| project.project | Project | name, user_id, partner_id, date_start, date, task_ids, company_id, stage_id |
| project.task | Task | name, project_id, user_ids, stage_id, date_deadline, priority, kanban_state, description, parent_id, child_ids, tag_ids |
| project.tags | Task Tags | name, color |

## HR / Employees

| Model | Description | Key Fields |
|-------|-------------|------------|
| hr.employee | Employee | name, user_id, department_id, job_id, parent_id, coach_id, work_email, work_phone, company_id |
| hr.department | Department | name, manager_id, parent_id, company_id |
| hr.contract | Employee Contract | name, employee_id, department_id, job_id, date_start, date_end, wage, state |
| hr.leave | Time Off | employee_id, holiday_status_id, date_from, date_to, state, number_of_days |
| hr.expense | Expense | name, employee_id, product_id, total_amount, state, date |

## Contacts

| Model | Description | Key Fields |
|-------|-------------|------------|
| res.partner | Contact / Company | name, email, phone, mobile, street, city, state_id, country_id, zip, is_company, parent_id, company_id, type, vat |
| res.company | Company | name, partner_id, currency_id, logo |
| res.users | User | name, login, partner_id, company_id, company_ids, groups_id |
| res.country | Country | name, code |
| res.country.state | State / Province | name, code, country_id |
| res.currency | Currency | name, symbol, rate_ids |

**partner type values:** contact, invoice, delivery, other, private

## Products

| Model | Description | Key Fields |
|-------|-------------|------------|
| product.template | Product Template | name, type, list_price, standard_price, categ_id, sale_ok, purchase_ok, uom_id, image_1920, description_sale |
| product.product | Product Variant | product_tmpl_id, default_code, barcode, combination_indices |
| product.category | Product Category | name, parent_id, complete_name |
| product.pricelist | Pricelist | name, currency_id, item_ids, company_id |
| uom.uom | Unit of Measure | name, category_id, factor, uom_type |

**product type values:** consu (Consumable), service (Service), product (Storable Product — requires Inventory module)

## Manufacturing (MRP)

| Model | Description | Key Fields |
|-------|-------------|------------|
| mrp.production | Manufacturing Order | name, product_id, product_qty, bom_id, state, date_start, date_finished, move_raw_ids, move_finished_ids |
| mrp.bom | Bill of Materials | product_tmpl_id, product_qty, type, bom_line_ids |
| mrp.bom.line | BoM Line | bom_id, product_id, product_qty |

## Common Technical Models

| Model | Description | Use Case |
|-------|-------------|----------|
| ir.sequence | Sequence Generator | Auto-numbering (e.g., custom reference numbers) |
| ir.attachment | Attachment | File storage |
| ir.cron | Scheduled Action | Periodic tasks |
| mail.template | Email Template | Automated emails |
| mail.activity | Activity | Follow-up activities |
| ir.default | Default Values | Default field values per company/user |

## Model Relationships Map

Key relationships to understand:

```
res.partner ──< sale.order ──< sale.order.line ──> product.product
     │                │
     │                └──> account.move (invoice) ──< account.move.line
     │
     ├──< purchase.order ──< purchase.order.line
     │
     ├──< stock.picking ──< stock.move ──< stock.move.line
     │
     ├──< crm.lead
     │
     └──< project.project ──< project.task

hr.employee ──> res.users ──> res.partner
     │
     ├──< hr.contract
     ├──< hr.leave
     └──< hr.expense
```

`──<` means One2many (parent has many children)
`──>` means Many2one (child points to parent)
