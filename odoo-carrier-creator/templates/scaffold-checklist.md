# Carrier Module Scaffold Checklist

Use this checklist when creating a new carrier module. Replace `<provider>` with the actual provider key.

## Files to Create (in order)

### 1. `delivery_<provider>/__manifest__.py`
- [ ] `name`: "<Provider Name> Shipping"
- [ ] `category`: "Inventory/Delivery"
- [ ] `version`: "<odoo_version>.1.0.0"
- [ ] `depends`: `['stock_delivery', 'mail']`
- [ ] `data` list includes XML files in correct order (security first, then data, then views)
- [ ] `license`: 'LGPL-3' or 'OEEL-1'
- [ ] `application`: True (standard for carrier modules)

### 2. `delivery_<provider>/__init__.py`
- [ ] Imports `models` subdirectory
- [ ] Imports `controllers` if applicable

### 3. `delivery_<provider>/models/__init__.py`
- [ ] Imports `delivery_<provider>` (carrier model)
- [ ] Imports `<provider>_request` is NOT needed (it's a plain class, imported directly)
- [ ] Imports `stock_package_type` if extending
- [ ] Imports `stock_picking` if extending

### 4. `delivery_<provider>/models/<provider>_request.py`
- [ ] Class is plain Python (NOT `models.Model`)
- [ ] Constructor receives carrier record (sudoed) or credentials
- [ ] Has `_send_request()` central method with debug logging
- [ ] Uses `carrier.log_xml()` for request/response logging
- [ ] Has proper timeout on all requests (recommended: 30-90 seconds)
- [ ] Error handling raises `UserError` with clear messages
- [ ] Supports prod/test URL switching via `carrier.prod_environment` or configurable URL
- [ ] API methods: `create_shipment()`, `cancel_shipment()`, `get_tracking()` minimum
- [ ] If token-based auth: `_get_token()`, `_invalidate_token()`, `_is_auth_error()` methods
- [ ] If token-based auth: auth retry in `_send_request()` (retry once on auth error)
- [ ] Extended methods if needed: `get_label()`, `download_pod()`, `create_pickup()`, `get_manifest()`, `upload_image()`

### 5. `delivery_<provider>/models/delivery_<provider>.py`
- [ ] `_inherit = 'delivery.carrier'`
- [ ] `delivery_type` Selection extended with `selection_add`
- [ ] `ondelete` defined for the new selection value
- [ ] Credential fields have `groups="base.group_system"`
- [ ] All field names prefixed with `<provider>_`
- [ ] `_compute_can_generate_return()` overridden (call super first!)
- [ ] `_compute_supports_shipping_insurance()` overridden (call super first!)
- [ ] `<provider>_rate_shipment()` implemented with correct return dict
- [ ] `<provider>_send_shipping()` implemented with correct return list
- [ ] `<provider>_get_tracking_link()` implemented
- [ ] `<provider>_cancel_shipment()` implemented
- [ ] Phone formatting helper: `+`→`00`, strip spaces/dashes, max 15 chars
- [ ] Address helper with `unidecode` if carrier requires ASCII

### 5b. State Tracking Integration (if using `indaws_delivery_state_tracking`)
- [ ] `TRACKING_STATES` dict defined (code → generic_state + name)
- [ ] `_<prefix>_ensure_tracking_states()` creates `delivery.carrier.state` records
- [ ] `create()` override calls `_ensure_tracking_states()` for new carriers
- [ ] `write()` override calls `_ensure_tracking_states()` when delivery_type changes
- [ ] `send_shipping()` calls `picking._set_delivery_state()` after success
- [ ] `tracking_state_update()` method fetches API status and calls `_set_delivery_state()`
- [ ] If no cancel API: post message + let parent handle state
- [ ] If no rate API: return `product_id.lst_price` with warning message

### 5c. Extended Features (if carrier provides >4 endpoints)
- [ ] POD download: `<provider>_get_pod()` on carrier + button on picking
- [ ] Pickup creation: `<provider>_create_pickup()` on carrier + button on picking
- [ ] Manifest: `<provider>_get_manifest()` on carrier
- [ ] Image upload: `<provider>_upload_image()` on carrier
- [ ] Joint delivery: `<provider>_joint_delivery()` on carrier (if API supports batch ops)
- [ ] Extra picking fields for secondary references (`<provider>_admission_code`, `<provider>_locator`, `<provider>_pickup_code`)
- [ ] Buttons on stock.picking form with correct visibility rules (`delivery_type`, `carrier_tracking_ref`, `delivery_generic_state`)
- [ ] `views/stock_picking_views.xml` added to manifest `data` list

### 5d. Authentication (choose pattern, see references/provider-patterns.md)
- [ ] Pattern chosen: Basic Auth / API Key / OAuth2 / Session Token / SOAP embedded
- [ ] If token-cached: `<provider>_token` + `<provider>_token_expiry` fields (`groups="base.group_system"`, `copy=False`)
- [ ] If token-cached: auth retry logic in `_send_request()` with `retry_auth` parameter
- [ ] If token-cached: `_invalidate_token()` clears both token fields

### 6. `delivery_<provider>/models/stock_package_type.py` (optional)
- [ ] `_inherit = 'stock.package.type'`
- [ ] `package_carrier_type` Selection extended with `selection_add`

### 7. `delivery_<provider>/models/stock_picking.py` (optional)
- [ ] `_inherit = 'stock.picking'`
- [ ] Extra fields have `copy=False`
- [ ] No business logic here (keep in carrier model)

### 8. `delivery_<provider>/data/delivery_<provider>.xml`
- [ ] Default product.product for the carrier (type=service, sale_ok=False)
- [ ] Product category ref: `delivery.product_category_deliveries`
- [ ] Package types if applicable

### 9. `delivery_<provider>/views/delivery_<provider>.xml`
- [ ] Inherits `delivery.delivery_carrier_view_form`
- [ ] Fields wrapped in `<group>` with `invisible="delivery_type != '<provider>'"`
- [ ] Credentials in separate group with clear label
- [ ] Configuration in separate group

### 10. `delivery_<provider>/security/ir.model.access.csv` (if new models)
- [ ] Header: `id,name,model_id:id,group_id:id,perm_read,perm_write,perm_create,perm_unlink`
- [ ] Access for `base.group_user` (read) and appropriate admin group (write)

---

## Validation Checklist

### Interface Contracts
- [ ] `rate_shipment` returns `{'success': bool, 'price': float, 'error_message': str|False, 'warning_message': str|False}`
- [ ] `send_shipping` returns `[{'exact_price': float, 'tracking_number': str|False}]`
- [ ] `get_tracking_link` returns `str` or `False`
- [ ] `cancel_shipment` returns `None` or raises `UserError`

### Naming Consistency
- [ ] `delivery_type` key == method prefix == `package_carrier_type` value
- [ ] All carrier-specific fields start with `<provider>_`
- [ ] XML IDs follow pattern: `delivery_<provider>_*`

### Security
- [ ] API credentials have `groups="base.group_system"`
- [ ] No credentials logged in plain text
- [ ] `ir.model.access.csv` for all new models

### Robustness
- [ ] HTTP timeout set (recommended: 30-90 seconds)
- [ ] API errors caught and converted to UserError
- [ ] Connection errors handled gracefully
- [ ] Empty/None tracking numbers handled in get_tracking_link
- [ ] Multi-package pickings handled correctly
- [ ] Error handling is **per-endpoint** (different carriers use different error formats per service)
- [ ] Tracking errors log warnings instead of raising UserError (don't break cron jobs)
- [ ] Response key casing handled per-endpoint (some carriers mix lowercase/UPPERCASE between endpoints)
- [ ] Auth retry implemented for token-based carriers (retry once on session expiry)
- [ ] API version parameter set to highest available (e.g., VERSION=6 for max detail)
- [ ] Multi-reference responses handled (store primary in `carrier_tracking_ref`, extras in provider fields)

### Labels
- [ ] Check if carrier uses single or double base64 encoding
- [ ] Label reprint button on stock.picking (if carrier has a label endpoint)
- [ ] ZPL labels handled as text, PDF labels as binary

### Version Compatibility
- [ ] Odoo 19: `<list>` not `<tree>`, search views without `<group>`
- [ ] Odoo 18+: `_compute_display_name` if needed, `aggregator` not `group_operator`
- [ ] Odoo 18+: Do NOT use `numbercall` field in `ir.cron` XML (removed)
- [ ] All versions: `invisible` attribute syntax correct for target version

---

## Quick Reference: View Inheritance

The carrier form view is defined in `delivery/views/delivery_carrier_views.xml` with the ID `delivery.delivery_carrier_view_form`. The key group to target for provider-specific fields:

```xml
<!-- Your view inherits from the base carrier form -->
<field name="inherit_id" ref="delivery.delivery_carrier_view_form"/>
<field name="arch" type="xml">
    <!-- This group already exists in the base view for carrier credentials -->
    <group name="carrier_credential" invisible="delivery_type != '<provider>'">
        <!-- Your fields here -->
    </group>
</field>
```

If `carrier_credential` group doesn't work as xpath target, use:
```xml
<xpath expr="//field[@name='delivery_type']" position="after">
    <group invisible="delivery_type != '<provider>'" name="<provider>_config">
        <!-- Your fields -->
    </group>
</xpath>
```
