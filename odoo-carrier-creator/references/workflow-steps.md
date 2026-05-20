# Carrier Creator Workflow Steps

Complete step-by-step workflow for creating Odoo delivery carrier modules.

---

## STEP 0: Information Gathering (CRITICAL)

**NEVER proceed without collecting ALL required information.**

Use `AskUserQuestion` tool to gather:

### Required Information (Priority 1)

1. **Target Odoo Version:**
   - Which version: 16.0, 17.0, 18.0, or 19.0?

2. **Shipping Provider Name:**
   - Company name (e.g., MRW, SEUR, Correos Express, GLS, Nacex)
   - `delivery_type` technical key (e.g., `mrw`, `seur`, `correos_express`)

3. **Provider API Documentation:**
   - Does the user have API documentation? (URL or file)
   - Authentication method: API key, OAuth2, Basic Auth, Token?
   - API type: REST JSON, REST XML, SOAP?
   - Sandbox/test environment available?

4. **Features Required:**
   - Rate calculation (quote prices)?
   - Shipment creation (send packages)?
   - Label generation (PDF, ZPL, PNG)?
   - Tracking URL?
   - Shipment cancellation?
   - Return labels?
   - Pickup locations?
   - Multiple packages per shipment?
   - Insurance support?

5. **Provider-Specific Configuration:**
   - What credentials are needed? (API key, account number, user/password, etc.)
   - Service types available? (express, standard, economy, etc.)
   - Package types/sizes?
   - Weight units? (kg, lb)
   - Special fields? (contract number, client code, etc.)

6. **Architecture Approach:**
   - Option A: "I have the API docs and a clear plan" -> Proceed to implementation
   - Option B: "I need help analyzing the API" -> Enter Plan Mode
   - Option C: "Create the skeleton and I'll add API calls later" -> Create scaffold

### Destination and Reference Paths

7. **Destination Path:** Where to create the module?
8. **Odoo Source Path:** Path to Odoo community addons (for referencing `delivery`, `stock_delivery`)
9. **Odoo Enterprise Path:** Path to enterprise addons (for referencing `delivery_fedex_rest`, `delivery_sendcloud`, etc.)

**STOP HERE** - Wait for user's response before continuing.

---

## STEP 0.5: Plan Mode (OPTIONAL - If API Analysis Needed)

**Trigger:** User selected Option B or needs help designing the integration.

**Action:** Use `EnterPlanMode` tool.

In Plan Mode:

1. **Analyze Provider API:**
   - Read API documentation (if provided as files)
   - Identify endpoints for: rate, ship, track, cancel
   - Map API authentication flow
   - Identify request/response formats
   - Note error handling patterns

2. **Map to Odoo Interface:**
   - Map rate endpoint -> `<provider>_rate_shipment()`
   - Map ship endpoint -> `<provider>_send_shipping()`
   - Map tracking endpoint -> `<provider>_get_tracking_link()`
   - Map cancel endpoint -> `<provider>_cancel_shipment()`
   - Identify which API fields map to Odoo fields

3. **Design Configuration Fields:**
   - Credentials fields (with `groups="base.group_system"`)
   - Service type selection
   - Package type selection
   - Environment toggle (test/production)

4. **Design Module Structure:**
   - List all files to create
   - Define model fields
   - Plan request service class methods
   - Design error handling strategy

5. **Exit Plan Mode** with complete technical specification.

---

## STEP 1: Analysis and Planning

1. **Consult Reference Code** (if paths provided):
   - Read `delivery/models/delivery_carrier.py` to understand base fields
   - Read `stock_delivery/models/delivery_carrier.py` to understand dispatch pattern
   - Read `stock_delivery/models/stock_picking.py` to understand `send_to_shipper()` flow
   - Read an existing provider (e.g., `delivery_fedex_rest`) as implementation reference
   - Read `stock_delivery/models/delivery_request_objects.py` for DeliveryPackage/DeliveryCommodity

2. **Propose Development Plan:**
   Present to user:
   - **Module name:** `delivery_<provider>` (e.g., `delivery_mrw`)
   - **Target Odoo version:** Confirmed
   - **delivery_type key:** `<provider>` (e.g., `mrw`)
   - **Directory structure** (see [module-structure.md](module-structure.md))
   - **Model fields** for carrier configuration
   - **Request service class** methods mapping to API endpoints
   - **Label handling** strategy (PDF attachment on picking)
   - **Error handling** strategy
   - **Dependencies:** `['stock_delivery', 'mail']` minimum

3. **STOP HERE** - Wait for user confirmation ("CONFIRMATION REQUIRED").

---

## STEP 2: Module Creation (After Confirmation)

Generate files in this exact order:

### 1. `__manifest__.py`
```python
{
    'name': '<Provider Name> Shipping',
    'description': 'Send your shippings through <Provider> and track them online.',
    'category': 'Inventory/Delivery',
    'version': '<odoo_version>.1.0.0',
    'depends': ['stock_delivery', 'mail'],
    'data': [
        'data/delivery_<provider>.xml',
        'views/delivery_<provider>.xml',
    ],
    'license': 'LGPL-3',
}
```

### 2. `__init__.py` files

### 3. `models/<provider>_request.py` - Service class (Python pure, NOT an Odoo model)

This class encapsulates ALL HTTP communication with the carrier API. Pattern:

```python
import requests
from odoo import _
from odoo.exceptions import UserError

class <Provider>Request:
    def __init__(self, carrier):
        self.carrier = carrier
        # Extract credentials
        # Setup session/auth

    def _send_request(self, endpoint, method='GET', data=None):
        """Central HTTP request handler with logging."""
        # Build URL, headers, auth
        # Make request
        # Log if debug_logging enabled: carrier.log_xml(...)
        # Handle errors
        # Return parsed response

    def get_shipping_rate(self, ship_from, ship_to, packages, currency):
        """Call rate/quote API endpoint."""

    def create_shipment(self, ship_from, ship_to, packages, **kwargs):
        """Call shipment creation API endpoint.
        Returns: tracking_number, labels, price"""

    def cancel_shipment(self, tracking_ref):
        """Call cancellation API endpoint."""

    def get_label(self, tracking_ref):
        """Download shipping label (if separate endpoint)."""
```

### 4. `models/delivery_<provider>.py` - Carrier model extension

```python
class Delivery<Provider>(models.Model):
    _inherit = 'delivery.carrier'

    # 1. Extend delivery_type selection
    delivery_type = fields.Selection(
        selection_add=[('<provider>', '<Provider Name>')],
        ondelete={'<provider>': lambda recs: recs.write({
            'delivery_type': 'fixed', 'fixed_price': 0
        })}
    )

    # 2. Configuration fields (credentials with groups="base.group_system")
    <provider>_api_key = fields.Char(string="API Key", groups="base.group_system")
    <provider>_account = fields.Char(string="Account Number", groups="base.group_system")
    <provider>_service_type = fields.Selection([...], string="Service Type")
    <provider>_default_package_type_id = fields.Many2one('stock.package.type')
    <provider>_weight_unit = fields.Selection([('KG', 'Kilograms'), ('LB', 'Pounds')])
    <provider>_label_format = fields.Selection([('PDF', 'PDF'), ('ZPL', 'ZPL')])

    # 3. Override computed fields if needed
    def _compute_can_generate_return(self):
        super()._compute_can_generate_return()
        self.filtered(lambda c: c.delivery_type == '<provider>').can_generate_return = True

    def _compute_supports_shipping_insurance(self):
        super()._compute_supports_shipping_insurance()
        self.filtered(lambda c: c.delivery_type == '<provider>').supports_shipping_insurance = True

    # 4. The 4 mandatory methods
    def <provider>_rate_shipment(self, order): ...
    def <provider>_send_shipping(self, pickings): ...
    def <provider>_get_tracking_link(self, picking): ...
    def <provider>_cancel_shipment(self, picking): ...
```

### 5. `models/stock_package_type.py` (if provider has specific package types)

```python
class PackageType(models.Model):
    _inherit = 'stock.package.type'
    package_carrier_type = fields.Selection(
        selection_add=[('<provider>', '<Provider Name>')]
    )
```

### 6. `models/stock_picking.py` (if provider needs extra fields on picking)

Only if the provider requires storing extra data (like Sendcloud's `sendcloud_parcel_ref`):

```python
class StockPicking(models.Model):
    _inherit = 'stock.picking'
    <provider>_shipment_ref = fields.Char("Provider Reference", copy=False)
```

### 7. `data/delivery_<provider>.xml` - Demo/default data

Pre-configured package types and default product:

```xml
<?xml version="1.0" encoding="utf-8"?>
<odoo>
    <record id="product_product_delivery_<provider>" model="product.product">
        <field name="name"><Provider> Shipping</field>
        <field name="type">service</field>
        <field name="list_price">0</field>
        <field name="sale_ok">False</field>
        <field name="purchase_ok">False</field>
        <field name="categ_id" ref="delivery.product_category_deliveries"/>
    </record>

    <!-- Package types if applicable -->
    <record id="<provider>_package_standard" model="stock.package.type">
        <field name="name"><Provider> Standard Box</field>
        <field name="package_carrier_type"><provider></field>
        <field name="shipper_package_code">STANDARD</field>
    </record>
</odoo>
```

### 8. `views/delivery_<provider>.xml` - Form view extension

```xml
<?xml version="1.0" encoding="utf-8"?>
<odoo>
    <record id="delivery_<provider>_form_view" model="ir.ui.view">
        <field name="name">delivery.carrier.form.<provider></field>
        <field name="model">delivery.carrier</field>
        <field name="inherit_id" ref="delivery.delivery_carrier_view_form"/>
        <field name="arch" type="xml">
            <group name="carrier_credential" invisible="delivery_type != '<provider>'">
                <group string="<Provider> Credentials">
                    <field name="<provider>_api_key"/>
                    <field name="<provider>_account"/>
                </group>
                <group string="<Provider> Configuration">
                    <field name="<provider>_service_type"/>
                    <field name="<provider>_default_package_type_id"/>
                    <field name="<provider>_weight_unit"/>
                    <field name="<provider>_label_format"/>
                </group>
            </group>
        </field>
    </record>
</odoo>
```

### 9. `security/ir.model.access.csv` (if new models created)

---

## STEP 3: Implementation Details

### Integration with `indaws_delivery_state_tracking` (CRITICAL)

When the module depends on `indaws_delivery_state_tracking`, implement these 3 patterns:

**a) Tracking states dictionary** -- Define the mapping from carrier codes to generic states:
```python
# If <=20 codes: put in <provider>_request.py
# If >50 codes: create <provider>_master_data.py
TRACKING_STATES = {
    "code": ("generic_state", "Human Name"),
    # generic_state is one of: pending, picked_up, in_transit,
    # out_for_delivery, delivered, incident, returned, cancelled
}
```

**b) Auto-create carrier states** on create/write:
```python
@api.model_create_multi
def create(self, vals_list):
    carriers = super().create(vals_list)
    for carrier in carriers:
        if carrier.delivery_type == '<provider>':
            carrier._<prefix>_ensure_tracking_states()
    return carriers

def write(self, vals):
    res = super().write(vals)
    if vals.get("delivery_type") == "<provider>":
        for carrier in self:
            carrier._<prefix>_ensure_tracking_states()
    return res

def _<prefix>_ensure_tracking_states(self):
    """Create delivery.carrier.state records for this carrier."""
    self.ensure_one()
    State = self.env["delivery.carrier.state"]
    existing_codes = set(
        State.search([("carrier_id", "=", self.id)]).mapped("code")
    )
    seq = 10
    for code, (generic, name) in TRACKING_STATES.items():
        if code not in existing_codes:
            State.create({
                "carrier_id": self.id,
                "code": code,
                "name": name,
                "generic_state": generic,
                "sequence": seq,
            })
        seq += 10
```

**c) Set state after shipping and tracking** -- Call `_set_delivery_state()`:
```python
# In send_shipping, after successful creation:
picking._set_delivery_state("pending_code", note=_("Shipment registered"))

# In tracking_state_update:
picking._set_delivery_state(str(code), note="[%s] %s" % (code, desc))
```

**d) Cancel: parent handles the state** -- `indaws_delivery_state_tracking.cancel_shipment()` automatically sets state to 'cancelled'. The provider only needs to call the carrier cancel API (if it exists) or post a message.

### Missing API Fallbacks

Some carriers lack rate or cancel APIs. Use these patterns:

**No rate API** (e.g., Correos Express):
```python
def <provider>_rate_shipment(self, order):
    return {
        "success": True,
        "price": self.product_id.lst_price,
        "error_message": _(
            "<Provider> does not provide a rate API. "
            "Using the carrier product price as estimate."
        ),
        "warning_message": _(
            "<Provider> does not provide a rate API. "
            "Using the carrier product price as estimate."
        ),
    }
```

**No cancel API** (e.g., Correos Express):
```python
def <provider>_cancel_shipment(self, pickings):
    for picking in pickings.filtered("carrier_tracking_ref"):
        picking.message_post(body=_(
            "<Provider> does not provide an API to cancel "
            "shipments. Create a new shipment if needed."
        ))
    # Parent cancel_shipment() handles state -> 'cancelled'
```

### Label Handling Pattern

Labels can come in different ways depending on the carrier:

| Pattern | Example Carrier | Description |
|---------|----------------|-------------|
| **Inline in creation response** | Correos Express, GLS | Label returned in the shipment creation response |
| **Separate endpoint** | SEUR ATLAS | Must call a second endpoint to fetch labels |
| **Single base64** | SEUR, GLS | Standard `base64.b64decode(data)` |
| **Double base64** | Correos Express | `base64.b64decode(base64.b64decode(data))` |

Attach labels to the picking via `message_post` with `attachments` parameter:

```python
def <provider>_send_shipping(self, pickings):
    res = []
    for picking in pickings:
        request = <Provider>Request(self)
        response = request.create_shipment(...)

        # Attach label(s) - adapt decoding to carrier
        attachments = []
        for idx, label_b64 in enumerate(response.get('labels', [])):
            if is_pdf:
                # Single decode (most carriers):
                raw = base64.b64decode(label_b64)
                # Double decode (e.g., Correos Express):
                # raw = base64.b64decode(base64.b64decode(label_b64))
                attachments.append(("label_%s_%d.pdf" % (tracking, idx + 1), raw))
            else:
                # ZPL: text content
                attachments.append(("label_%s_%d.txt" % (tracking, idx + 1), label_b64.encode("utf-8")))

        picking.message_post(
            body=_("Shipment created with %s. Tracking: %s", self.name, tracking),
            attachments=attachments,
        )

        res.append({
            'exact_price': response.get('price', 0.0),
            'tracking_number': tracking,
        })
    return res
```

**Label reprint button** -- Add a button on stock.picking for reprinting labels:
```xml
<button name="<provider>_get_label" string="Reprint Label"
        type="object"
        invisible="delivery_type != '<provider>' or not carrier_tracking_ref"/>
```

### Package Handling

Use the built-in package system from `stock_delivery`:

```python
def <provider>_send_shipping(self, pickings):
    for picking in pickings:
        packages = self._get_packages_from_picking(
            picking, self.<provider>_default_package_type_id
        )
        for package in packages:
            # package.weight       -> float (user UoM)
            # package.dimension    -> {'length': x, 'width': y, 'height': z}
            # package.commodities  -> [DeliveryCommodity, ...]
            # package.total_cost   -> float (declared value)
            # package.currency_id  -> res.currency
            # package.name         -> str or None
```

### Weight Conversion Pattern

```python
def _<provider>_convert_weight(self, weight):
    """Convert from Odoo UoM to carrier UoM."""
    if self.<provider>_weight_unit == 'KG':
        target = self.env.ref('uom.product_uom_kgm')
    else:
        target = self.env.ref('uom.product_uom_lb')
    source = self.env['product.template']._get_weight_uom_id_from_ir_config_parameter()
    return source._compute_quantity(weight, target, round=False)
```

### Error Handling Pattern

```python
def <provider>_send_shipping(self, pickings):
    request = <Provider>Request(self)
    res = []
    for picking in pickings:
        try:
            response = request.create_shipment(...)
        except UserError:
            raise
        except Exception as e:
            raise UserError(
                _("Error sending shipment to %s:\n%s", self.name, str(e))
            )
        # ... process response
    return res
```

### Debug Logging Pattern

Use the built-in `log_xml()` from `delivery.carrier`:

```python
class <Provider>Request:
    def __init__(self, carrier):
        self.logger = carrier.log_xml

    def _send_request(self, endpoint, method='GET', data=None):
        self.logger(
            '%s %s\n%s' % (method, url, json.dumps(data, indent=2)),
            '<provider> request %s' % endpoint
        )
        response = self.session.request(method=method, url=url, json=data)
        self.logger(
            '%s %s' % (response.status_code, response.text),
            '<provider> response %s' % endpoint
        )
```

### Auth Retry Pattern (for token/session-based carriers)

When using cached tokens, the session can expire **during** an operation. Add retry logic to `_send_request()`:

```python
def _send_request(self, endpoint, data, retry_auth=True):
    token = self._get_token()
    headers = {'Authorization': 'Bearer %s' % token}
    response = self.session.post(url, json=data, headers=headers, timeout=90)
    result = response.json()

    # Retry once on auth expiry (carrier returns error code for expired session)
    if retry_auth and self._is_auth_error(result):
        self._invalidate_token()
        return self._send_request(endpoint, data, retry_auth=False)

    return result
```

See [provider-patterns.md](provider-patterns.md) for the complete pattern with `_is_auth_error()` and `_invalidate_token()`.

### Extended Features Pattern (POD, Pickup, Manifest, Images)

For carriers with >4 endpoints, organize `delivery_carrier.py` by section. See [provider-patterns.md](provider-patterns.md) "Extended Features" section for templates covering:
- POD (Proof of Delivery) download + attachment
- Pickup creation
- Manifest generation
- Image upload
- Joint delivery/pickup operations

---

## STEP 4: Final Validation

1. **Structural validation:**
   - `__manifest__.py` has correct dependencies (`stock_delivery`, `mail`)
   - All `__init__.py` files import correctly
   - `data/` XML files reference correct external IDs
   - Views inherit correct parent views (`delivery.delivery_carrier_view_form`)

2. **Interface contract validation:**
   - `<provider>_rate_shipment()` returns `{'success', 'price', 'error_message', 'warning_message'}`
   - `<provider>_send_shipping()` returns `[{'exact_price', 'tracking_number'}]`
   - `<provider>_get_tracking_link()` returns `str` or `False`
   - `<provider>_cancel_shipment()` returns `None` or raises `UserError`

3. **Security validation:**
   - API credentials use `groups="base.group_system"`
   - No credentials in logs (use `****` masking)
   - `ir.model.access.csv` for any new models

4. **delivery_type consistency:**
   - `delivery_type` selection value matches ALL method prefixes
   - `ondelete` handler defined for the selection value
   - `package_carrier_type` selection value matches (if extending stock.package.type)

5. **Version-specific validation:**
   - Odoo 19.0: `<list>` not `<tree>`, no `<group>` in search views
   - Odoo 18.0+: `_compute_display_name` not `name_get()`, `aggregator` not `group_operator`
   - All versions: Check XML `invisible` attribute syntax per version

6. **Present summary** of all created files to user.
