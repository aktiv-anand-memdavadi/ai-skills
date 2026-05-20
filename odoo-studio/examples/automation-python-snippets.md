# Automation Python Snippets — Paste-Ready for Studio

## 1. Auto-Set a Field Value on Creation

**Trigger:** on_create | **Model:** Any
```python
# Set a default status and timestamp when record is created
record.write({
    'x_studio_status': 'new',
    'x_studio_created_date': datetime.datetime.now(),
})
```

## 2. Generate a Sequence Number on Creation

**Trigger:** on_create | **Model:** Any
```python
# Auto-generate a custom reference number using ir.sequence
# First create the sequence: Settings > Technical > Sequences & Identifiers > Sequences
if not record.x_studio_reference:
    ref = env['ir.sequence'].next_by_code('custom.your.sequence.code')
    if ref:
        record.write({'x_studio_reference': ref})
```

## 3. Send Notification When Stage Changes

**Trigger:** on_write | **Trigger Fields:** stage_id (or x_studio_stage) | **Model:** Any with chatter
```python
# Send a notification to followers when stage changes
record.message_post(
    body='Stage changed to: <strong>%s</strong>' % record.stage_id.name,
    subject='Stage Update: %s' % record.name,
    message_type='comment',
    subtype_xmlid='mail.mt_comment',
)
```

## 4. Send Email Using a Template on Confirmation

**Trigger:** on_write | **Trigger Fields:** state | **Model:** sale.order
```python
# Send email when sale order is confirmed
if record.state == 'sale':
    template = env.ref('sale.email_template_edi_sale')
    template.send_mail(record.id, force_send=True)
```

## 5. Calculate Total from Lines

**Trigger:** on_create_or_write | **Model:** Parent model with One2many lines
```python
# Recalculate a custom total field from order lines
total = sum(line.price_subtotal for line in record.order_line)
margin = sum(line.x_studio_margin for line in record.order_line) if record.order_line else 0
record.write({
    'x_studio_custom_total': total,
    'x_studio_total_margin': margin,
})
```

## 6. Auto-Assign Responsible Based on Rules

**Trigger:** on_create | **Model:** crm.lead or project.task
```python
# Auto-assign user based on team or category
if record.team_id and record.team_id.user_id:
    record.write({'user_id': record.team_id.user_id.id})
elif record.partner_id and record.partner_id.user_id:
    record.write({'user_id': record.partner_id.user_id.id})
```

## 7. Create a Follow-Up Activity

**Trigger:** on_create or on_write | **Model:** Any with mail.activity.mixin
```python
# Create a follow-up activity due in 3 days
if record.state == 'sale' and not record.activity_ids.filtered(lambda a: a.activity_type_id.name == 'To Do'):
    record.activity_schedule(
        'mail.mail_activity_data_todo',
        date_deadline=datetime.date.today() + datetime.timedelta(days=3),
        summary='Follow up with customer after confirmation',
        user_id=record.user_id.id or env.uid,
    )
```

## 8. Validate Before Confirming (Raise Error)

**Trigger:** on_write | **Trigger Fields:** state | **Model:** sale.order
```python
# Prevent confirmation if custom conditions are not met
if record.state == 'sale':
    if not record.x_studio_approved_by:
        raise UserError('Cannot confirm: the order must be approved first. Please set the "Approved By" field.')
    if record.amount_total <= 0:
        raise UserError('Cannot confirm: order total must be greater than zero.')
```

## 9. Copy Field Values Between Related Records

**Trigger:** on_write | **Trigger Fields:** state | **Model:** sale.order
```python
# When SO is confirmed, copy custom fields to the generated invoice(s)
if record.state == 'sale':
    invoices = env['account.move'].search([
        ('invoice_origin', '=', record.name),
        ('move_type', '=', 'out_invoice'),
    ])
    for inv in invoices:
        inv.write({
            'x_studio_project_name': record.x_studio_project_name,
            'x_studio_delivery_notes': record.x_studio_delivery_notes,
        })
```

## 10. Scheduled Action: Archive Old Records

**Type:** Scheduled Action (ir.cron) | **Interval:** 1 Day | **Model:** crm.lead
```python
# Archive leads that have been inactive for 90 days
cutoff = datetime.date.today() - datetime.timedelta(days=90)
old_leads = model.search([
    ('active', '=', True),
    ('stage_id.is_won', '=', False),
    ('write_date', '<', cutoff.strftime('%Y-%m-%d')),
    ('type', '=', 'lead'),
])
if old_leads:
    old_leads.write({'active': False})
    log('Archived %d old leads' % len(old_leads))
```

## 11. Scheduled Action: Send Reminder Emails

**Type:** Scheduled Action (ir.cron) | **Interval:** 1 Day | **Model:** sale.order
```python
# Send reminder for quotations expiring in 3 days
target_date = datetime.date.today() + datetime.timedelta(days=3)
expiring = model.search([
    ('state', '=', 'draft'),
    ('validity_date', '=', target_date.strftime('%Y-%m-%d')),
])
for order in expiring:
    order.message_post(
        body='Reminder: This quotation expires on %s.' % order.validity_date,
        subject='Quotation Expiring Soon',
        partner_ids=[order.partner_id.id],
        message_type='comment',
        subtype_xmlid='mail.mt_comment',
    )
    log('Sent expiry reminder for %s' % order.name)
```

## 12. Multi-Record Server Action (Context Menu)

**Type:** Server Action (ir.actions.server) | **Binding:** sale.order (Action menu)
```python
# Mark selected records as reviewed (triggered from Action dropdown on list view)
for rec in records:
    rec.write({
        'x_studio_reviewed': True,
        'x_studio_reviewed_by': env.uid,
        'x_studio_review_date': datetime.date.today(),
    })
    rec.message_post(body='Marked as reviewed by %s' % env.user.name)
```

## 13. Prevent Deletion with Validation

**Trigger:** on_unlink | **Model:** Any
```python
# Prevent deletion of confirmed records
for rec in records:
    if rec.state not in ('draft', 'cancel'):
        raise UserError('Cannot delete %s: only draft or cancelled records can be deleted.' % rec.name)
```

## 14. Auto-Subscribe Followers

**Trigger:** on_create | **Model:** Any with mail.thread
```python
# Auto-subscribe the sales manager and team members as followers
partner_ids = []
if record.team_id and record.team_id.user_id:
    partner_ids.append(record.team_id.user_id.partner_id.id)
for member in record.team_id.member_ids:
    if member.partner_id:
        partner_ids.append(member.partner_id.id)
if partner_ids:
    record.message_subscribe(partner_ids=partner_ids)
```

## 15. Webhook Handler — Update Record from External Data (v17+)

**Trigger:** on_webhook | **Model:** sale.order
```python
# Process incoming webhook data
# Access payload via env.context
payload = env.context.get('webhook_payload', {})
if payload:
    order_ref = payload.get('order_reference')
    status = payload.get('status')
    if order_ref and status:
        orders = env['sale.order'].search([('name', '=', order_ref)], limit=1)
        if orders:
            orders.write({'x_studio_external_status': status})
            log('Updated order %s with external status: %s' % (order_ref, status))
```
