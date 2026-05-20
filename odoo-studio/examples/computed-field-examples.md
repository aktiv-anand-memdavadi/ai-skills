# Computed Field Examples — Paste-Ready for Studio

Paste these into the "Compute" field when creating/editing a field in Studio, or via Settings > Technical > Database Structure > Models > Fields > Compute.

All examples use the standard `for record in self:` loop format required by Studio.

---

## 1. Full Name from First + Last Name

**Field:** x_studio_full_name (Char) | **Model:** res.partner or custom model
```python
for record in self:
    first = record.x_studio_first_name or ''
    last = record.x_studio_last_name or ''
    record['x_studio_full_name'] = ('%s %s' % (first, last)).strip()
```

## 2. Age from Birth Date

**Field:** x_studio_age (Integer) | **Model:** Any with a date field
```python
for record in self:
    if record.x_studio_birth_date:
        today = datetime.date.today()
        born = record.x_studio_birth_date
        age = today.year - born.year - ((today.month, today.day) < (born.month, born.day))
        record['x_studio_age'] = age
    else:
        record['x_studio_age'] = 0
```

## 3. Days Until Deadline

**Field:** x_studio_days_remaining (Integer) | **Model:** Any with a date/deadline field
```python
for record in self:
    if record.date_deadline:
        delta = record.date_deadline - datetime.date.today()
        record['x_studio_days_remaining'] = delta.days
    else:
        record['x_studio_days_remaining'] = 0
```

## 4. Total from One2many Lines (Sum)

**Field:** x_studio_total_qty (Float) | **Model:** sale.order
```python
for record in self:
    record['x_studio_total_qty'] = sum(line.product_uom_qty for line in record.order_line)
```

## 5. Count of Related Records

**Field:** x_studio_task_count (Integer) | **Model:** project.project
```python
for record in self:
    record['x_studio_task_count'] = len(record.task_ids)
```

## 6. Concatenation with Formatting

**Field:** x_studio_display_ref (Char) | **Model:** sale.order
```python
for record in self:
    parts = [record.name or '']
    if record.client_order_ref:
        parts.append(record.client_order_ref)
    if record.x_studio_project_name:
        parts.append(record.x_studio_project_name)
    record['x_studio_display_ref'] = ' / '.join(parts)
```

## 7. Conditional Status Text

**Field:** x_studio_tier (Selection: basic/standard/premium) | **Model:** sale.order
```python
for record in self:
    if record.amount_total >= 10000:
        record['x_studio_tier'] = 'premium'
    elif record.amount_total >= 1000:
        record['x_studio_tier'] = 'standard'
    else:
        record['x_studio_tier'] = 'basic'
```

## 8. Margin Percentage

**Field:** x_studio_margin_percent (Float) | **Model:** sale.order or account.move.line
```python
for record in self:
    if record.price_subtotal:
        cost = record.product_id.standard_price * record.product_uom_qty if record.product_id else 0
        margin = record.price_subtotal - cost
        record['x_studio_margin_percent'] = (margin / record.price_subtotal) * 100
    else:
        record['x_studio_margin_percent'] = 0.0
```

## 9. Weighted Average from Lines

**Field:** x_studio_weighted_avg_price (Float) | **Model:** purchase.order
```python
for record in self:
    total_qty = sum(line.product_qty for line in record.order_line)
    if total_qty:
        weighted_sum = sum(line.price_unit * line.product_qty for line in record.order_line)
        record['x_studio_weighted_avg_price'] = weighted_sum / total_qty
    else:
        record['x_studio_weighted_avg_price'] = 0.0
```

## 10. Related Record Lookup (Following a Chain)

**Field:** x_studio_customer_city (Char) | **Model:** sale.order
```python
for record in self:
    if record.partner_id and record.partner_id.city:
        record['x_studio_customer_city'] = record.partner_id.city
    else:
        record['x_studio_customer_city'] = ''
```

## 11. Boolean Flag Based on Condition

**Field:** x_studio_is_overdue (Boolean) | **Model:** sale.order
```python
for record in self:
    if record.validity_date and record.state == 'draft':
        record['x_studio_is_overdue'] = record.validity_date < datetime.date.today()
    else:
        record['x_studio_is_overdue'] = False
```

## 12. Duration Between Two Dates (in Hours)

**Field:** x_studio_duration_hours (Float) | **Model:** Any with two datetime fields
```python
for record in self:
    if record.x_studio_start_datetime and record.x_studio_end_datetime:
        delta = record.x_studio_end_datetime - record.x_studio_start_datetime
        record['x_studio_duration_hours'] = delta.total_seconds() / 3600.0
    else:
        record['x_studio_duration_hours'] = 0.0
```

## 13. Percentage Complete

**Field:** x_studio_completion_pct (Float) | **Model:** project.project
```python
for record in self:
    total = len(record.task_ids)
    if total:
        done = len(record.task_ids.filtered(lambda t: t.stage_id.fold))
        record['x_studio_completion_pct'] = (done / total) * 100
    else:
        record['x_studio_completion_pct'] = 0.0
```

## Important Notes

- **No @api.depends:** Studio computed fields cannot declare dependencies. Stored fields recompute only when the record itself is written. Non-stored fields recompute on every read.
- **Use non-stored** for fields that depend on related models (e.g., summing lines) if real-time accuracy is needed — this has a performance cost on large datasets.
- **Use stored** for fields used in search/filter/group-by — non-stored fields cannot be searched.
- **Workaround for stale stored fields:** Create an automated action on the related model's `on_write` that touches the parent record (e.g., `record.order_id.write({'x_studio_trigger': True})`) to force recomputation.
