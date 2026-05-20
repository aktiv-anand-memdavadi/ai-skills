# Provider Implementation Patterns

## Pattern 1: Simple REST API (Most Common)

Used by: FedEx REST, DHL REST, UPS REST, Shiprocket, Envia

### Structure:
```
delivery_<provider>/
├── models/
│   ├── delivery_<provider>.py     # Carrier model + 4 methods
│   └── <provider>_request.py      # HTTP service class
```

### Request Class Pattern:

```python
import json
import requests
from odoo import _
from odoo.exceptions import UserError


class <Provider>Request:
    """Encapsulates HTTP communication with <Provider> API.

    This is a plain Python class, NOT an Odoo model.
    It receives the carrier record for credentials and logging.
    """

    BASE_URL_TEST = 'https://api-sandbox.<provider>.com/v1/'
    BASE_URL_PROD = 'https://api.<provider>.com/v1/'

    def __init__(self, carrier):
        self.carrier = carrier
        self.base_url = self.BASE_URL_PROD if carrier.prod_environment else self.BASE_URL_TEST
        self.session = requests.Session()
        # Setup authentication
        self.session.headers.update({
            'Content-Type': 'application/json',
            'Authorization': 'Bearer %s' % carrier.sudo().<provider>_api_key,
        })

    def _send_request(self, endpoint, method='GET', data=None, params=None):
        """Central request handler with debug logging.

        :param str endpoint: API endpoint path (e.g., 'shipments')
        :param str method: HTTP method
        :param dict data: JSON body for POST/PUT
        :param dict params: Query parameters for GET
        :return: parsed JSON response
        :raises UserError: on HTTP errors or API errors
        """
        url = self.base_url + endpoint

        # Log request if debug enabled
        self.carrier.log_xml(
            '%s %s\nParams: %s\nBody: %s' % (method, url, params, json.dumps(data, indent=2, default=str)),
            '<provider> request'
        )

        try:
            response = self.session.request(
                method=method,
                url=url,
                json=data,
                params=params,
                timeout=30,
            )
        except requests.exceptions.Timeout:
            raise UserError(_('%s API is not responding. Please retry later.', '<Provider>'))
        except requests.exceptions.ConnectionError:
            raise UserError(_('Could not connect to %s API. Check your internet connection.', '<Provider>'))

        # Log response
        self.carrier.log_xml(
            '%s %s' % (response.status_code, response.text[:2000]),
            '<provider> response'
        )

        if response.status_code >= 400:
            self._handle_error(response)

        return response.json()

    def _handle_error(self, response):
        """Parse API error response and raise UserError."""
        try:
            error_data = response.json()
            message = error_data.get('message') or error_data.get('error') or str(error_data)
        except (ValueError, KeyError):
            message = response.text or 'HTTP %s' % response.status_code
        raise UserError(_('%s API Error:\n%s', '<Provider>', message))

    # --- API Methods ---

    def get_rate(self, ship_from, ship_to, packages, currency):
        """Get shipping rate quote.

        :param res.partner ship_from: origin address
        :param res.partner ship_to: destination address
        :param list packages: list of DeliveryPackage
        :param str currency: currency code (e.g., 'EUR')
        :return: dict with 'price' key
        """
        data = self._prepare_rate_data(ship_from, ship_to, packages, currency)
        response = self._send_request('rates', method='POST', data=data)
        return {
            'price': float(response['rate']['amount']),
        }

    def create_shipment(self, ship_from, ship_to, packages, **kwargs):
        """Create shipment and get tracking + labels.

        :return: dict with 'tracking_number', 'label_data', 'price'
        """
        data = self._prepare_shipment_data(ship_from, ship_to, packages, **kwargs)
        response = self._send_request('shipments', method='POST', data=data)
        return {
            'tracking_number': response['shipment']['tracking_number'],
            'label_data': response['shipment']['label'],  # base64 or URL
            'price': float(response['shipment'].get('rate', {}).get('amount', 0)),
        }

    def cancel_shipment(self, tracking_ref):
        """Cancel an existing shipment.

        :param str tracking_ref: tracking number to cancel
        :return: dict with 'success' key
        """
        response = self._send_request(
            'shipments/%s/cancel' % tracking_ref,
            method='POST'
        )
        return {'success': response.get('status') == 'cancelled'}

    # --- Data Preparation Helpers ---

    def _prepare_address(self, partner):
        """Convert res.partner to API address format."""
        return {
            'name': partner.name or '',
            'company': partner.commercial_company_name or '',
            'street': partner.street or '',
            'street2': partner.street2 or '',
            'city': partner.city or '',
            'state': partner.state_id.code or '',
            'zip': partner.zip or '',
            'country': partner.country_id.code or '',
            'phone': partner.phone or partner.mobile or '',
            'email': partner.email or '',
        }

    def _prepare_rate_data(self, ship_from, ship_to, packages, currency):
        """Build rate request payload."""
        return {
            'from': self._prepare_address(ship_from),
            'to': self._prepare_address(ship_to),
            'packages': [self._prepare_package(pkg) for pkg in packages],
            'currency': currency,
            'service_type': self.carrier.<provider>_service_type,
        }

    def _prepare_shipment_data(self, ship_from, ship_to, packages, **kwargs):
        """Build shipment creation payload."""
        data = self._prepare_rate_data(ship_from, ship_to, packages,
                                        kwargs.get('currency', 'EUR'))
        data.update({
            'label_format': self.carrier.<provider>_label_format,
            'reference': kwargs.get('order_name', ''),
        })
        return data

    def _prepare_package(self, package):
        """Convert DeliveryPackage to API format."""
        weight = self.carrier._<provider>_convert_weight(package.weight)
        return {
            'weight': weight,
            'length': package.dimension.get('length', 0),
            'width': package.dimension.get('width', 0),
            'height': package.dimension.get('height', 0),
            'declared_value': package.total_cost,
        }
```

### Carrier Model Pattern:

```python
import base64
import logging
from markupsafe import Markup

from odoo import _, api, fields, models
from odoo.exceptions import UserError

from .<provider>_request import <Provider>Request

_logger = logging.getLogger(__name__)


class Delivery<Provider>(models.Model):
    _inherit = 'delivery.carrier'

    delivery_type = fields.Selection(
        selection_add=[('<provider>', '<Provider Name>')],
        ondelete={'<provider>': lambda recs: recs.write({
            'delivery_type': 'fixed', 'fixed_price': 0,
        })}
    )

    # --- Credentials (ALWAYS with groups="base.group_system") ---
    <provider>_api_key = fields.Char(
        string="API Key",
        groups="base.group_system",
    )
    <provider>_account_number = fields.Char(
        string="Account Number",
        groups="base.group_system",
    )

    # --- Configuration ---
    <provider>_service_type = fields.Selection(
        selection=[
            ('standard', 'Standard'),
            ('express', 'Express'),
        ],
        string="Service Type",
        default='standard',
    )
    <provider>_default_package_type_id = fields.Many2one(
        'stock.package.type',
        string="Default Package Type",
    )
    <provider>_label_format = fields.Selection(
        selection=[('PDF', 'PDF'), ('ZPL', 'ZPL'), ('PNG', 'PNG')],
        string="Label Format",
        default='PDF',
    )
    <provider>_weight_unit = fields.Selection(
        selection=[('KG', 'Kilograms'), ('LB', 'Pounds')],
        string="Weight Unit",
        default='KG',
    )

    # --- Computed overrides ---
    @api.depends('delivery_type')
    def _compute_can_generate_return(self):
        super()._compute_can_generate_return()
        self.filtered(
            lambda c: c.delivery_type == '<provider>'
        ).can_generate_return = True  # Set False if returns not supported

    @api.depends('delivery_type')
    def _compute_supports_shipping_insurance(self):
        super()._compute_supports_shipping_insurance()
        self.filtered(
            lambda c: c.delivery_type == '<provider>'
        ).supports_shipping_insurance = False  # Set True if supported

    # --- Helper ---
    def _<provider>_convert_weight(self, weight):
        """Convert weight from user's UoM to carrier's UoM."""
        if self.<provider>_weight_unit == 'KG':
            target = self.env.ref('uom.product_uom_kgm')
        else:
            target = self.env.ref('uom.product_uom_lb')
        source = self.env['product.template']._get_weight_uom_id_from_ir_config_parameter()
        return source._compute_quantity(weight, target, round=False)

    # ===========================
    # MANDATORY METHOD 1: RATE
    # ===========================
    def <provider>_rate_shipment(self, order):
        request = <Provider>Request(self)
        try:
            packages = self._get_packages_from_order(
                order, self.<provider>_default_package_type_id
            )
            result = request.get_rate(
                ship_from=order.warehouse_id.partner_id,
                ship_to=order.partner_shipping_id,
                packages=packages,
                currency=order.currency_id.name,
            )
        except UserError as e:
            return {
                'success': False,
                'price': 0.0,
                'error_message': str(e),
                'warning_message': False,
            }

        return {
            'success': True,
            'price': result['price'],
            'error_message': False,
            'warning_message': False,
        }

    # ===========================
    # MANDATORY METHOD 2: SHIP
    # ===========================
    def <provider>_send_shipping(self, pickings):
        request = <Provider>Request(self)
        res = []
        for picking in pickings:
            packages = self._get_packages_from_picking(
                picking, self.<provider>_default_package_type_id
            )
            result = request.create_shipment(
                ship_from=picking.picking_type_id.warehouse_id.partner_id,
                ship_to=picking.partner_id,
                packages=packages,
                currency=picking.sale_id.currency_id.name or picking.company_id.currency_id.name,
                order_name=picking.sale_id.name or picking.name,
            )

            # Attach label
            if result.get('label_data'):
                label_binary = base64.b64decode(result['label_data'])
                label_name = '%s-%s.%s' % (
                    self._get_delivery_label_prefix(),
                    result['tracking_number'],
                    self.<provider>_label_format.lower(),
                )
                picking.message_post(
                    body=_("Shipment created with %s. Tracking: %s",
                           self.name, result['tracking_number']),
                    attachments=[(label_name, label_binary)],
                )

            res.append({
                'exact_price': result.get('price', 0.0),
                'tracking_number': result['tracking_number'],
            })
        return res

    # ===========================
    # MANDATORY METHOD 3: TRACK
    # ===========================
    def <provider>_get_tracking_link(self, picking):
        if not picking.carrier_tracking_ref:
            return False
        return 'https://tracking.<provider>.com/track?ref=%s' % picking.carrier_tracking_ref

    # ===========================
    # MANDATORY METHOD 4: CANCEL
    # ===========================
    def <provider>_cancel_shipment(self, pickings):
        request = <Provider>Request(self)
        for picking in pickings:
            if not picking.carrier_tracking_ref:
                continue
            result = request.cancel_shipment(picking.carrier_tracking_ref)
            if not result.get('success'):
                raise UserError(
                    _("Could not cancel shipment %s with %s",
                      picking.carrier_tracking_ref, self.name)
                )
```

---

## Pattern 2: Provider with Extra Models

Used by: Sendcloud (has `sendcloud.shipping.product` model)

When the carrier API has entities that need to be stored locally (shipping products, service lists, etc.):

```python
# models/my_provider_service.py
class MyProviderService(models.Model):
    _name = 'my_provider.service'
    _description = 'My Provider Shipping Service'

    name = fields.Char(required=True, readonly=True)
    code = fields.Char(required=True, readonly=True)
    carrier_name = fields.Char(readonly=True)
    max_weight = fields.Float(readonly=True)
    # ...
```

The carrier then has a Many2one to this model instead of a simple Selection for service type.

**Remember:** If you create new models, you MUST add `security/ir.model.access.csv`.

---

## Pattern 3: Provider with Cron Job

Used by: Starshipit (price polling)

When you need periodic updates from the carrier API:

```xml
<!-- data/ir_cron_data.xml -->
<odoo>
    <record id="ir_cron_<provider>_update" model="ir.cron">
        <field name="name"><Provider>: Fetch Updates</field>
        <field name="model_id" ref="stock.model_stock_picking"/>
        <field name="state">code</field>
        <field name="code">model._cron_<provider>_fetch_updates()</field>
        <field name="interval_number">1</field>
        <field name="interval_type">hours</field>
        <field name="active">True</field>
    </record>
</odoo>
```

```python
# In stock_picking.py extension:
class StockPicking(models.Model):
    _inherit = 'stock.picking'

    def _cron_<provider>_fetch_updates(self):
        pickings = self.search([
            ('carrier_id.delivery_type', '=', '<provider>'),
            ('carrier_tracking_ref', '!=', False),
            # ... additional filters
        ])
        for picking in pickings:
            # Call API, update fields
            pass
```

---

## Pattern 4: Provider with Webhook

Not natively implemented in Odoo 18, but if you need real-time status updates:

```python
# controllers/main.py
from odoo import http
from odoo.http import request

class <Provider>Controller(http.Controller):

    @http.route('/<provider>/webhook', type='json', auth='public', methods=['POST'], csrf=False)
    def webhook(self, **kwargs):
        data = request.get_json_data()
        # Verify webhook signature/token
        # Find picking by tracking ref
        # Update status
        return {'status': 'ok'}
```

**Remember:** Add `'controllers/__init__.py'` import and add controller to manifest if needed.

---

## Pattern 5: Multi-Package Shipment

When a picking has multiple packages (via put-in-pack):

```python
def <provider>_send_shipping(self, pickings):
    res = []
    for picking in pickings:
        packages = self._get_packages_from_picking(picking, self.<provider>_default_package_type_id)

        all_tracking = []
        total_price = 0.0

        for package in packages:
            result = request.create_shipment_package(
                ship_from=...,
                ship_to=...,
                package=package,
            )
            all_tracking.append(result['tracking_number'])
            total_price += result.get('price', 0.0)

            # Attach individual label
            # ...

        res.append({
            'exact_price': total_price,
            'tracking_number': ','.join(all_tracking),
        })
    return res
```

---

## Authentication Patterns

Real-world examples from Spanish carrier implementations:

### HTTP Basic Auth (Correos Express)

Simplest pattern. No token caching needed:
```python
class CorreosExpressRequest:
    def __init__(self, carrier):
        self.carrier = carrier

    def _get_auth(self):
        return (self.carrier.cex_username, self.carrier.cex_password)

    def _send_request(self, url, data):
        res = requests.post(
            url=url, auth=self._get_auth(), json=data, timeout=60
        )
```

### OAuth2 Bearer with Token Cache (SEUR ATLAS)

Token cached on carrier record with expiry field. Check before every request:
```python
# Fields on delivery.carrier:
seur_token = fields.Char(copy=False)
seur_token_expiry = fields.Datetime(copy=False)

# In request class:
def _get_token(self):
    now = fields.Datetime.now()
    # Reuse cached token if not expired (60s safety margin)
    if (self.carrier.seur_token
            and self.carrier.seur_token_expiry
            and self.carrier.seur_token_expiry > now + timedelta(seconds=60)):
        return self.carrier.seur_token
    # Request new token
    response = requests.post(self.token_url, data={
        'grant_type': 'password',  # or 'client_credentials'
        'client_id': self.carrier.sudo().seur_client_id,
        'client_secret': self.carrier.sudo().seur_client_secret,
        'username': self.carrier.sudo().seur_username,
        'password': self.carrier.sudo().seur_password,
    })
    token_data = response.json()
    expiry = now + timedelta(seconds=token_data['expires_in'])
    self.carrier.sudo().write({
        'seur_token': token_data['access_token'],
        'seur_token_expiry': expiry,
    })
    return token_data['access_token']
```

### API Key (Header)
```python
self.session.headers['Authorization'] = 'Bearer %s' % carrier.sudo().<provider>_api_key
```

### Session Token + Login Endpoint (Enlaza GTS)

Similar to OAuth2 but simpler: login with user/password, get a token + expiry. Token sent as Bearer.
Includes **auth retry** — if any endpoint returns auth error, invalidate token and retry once.

```python
# Fields on delivery.carrier:
<provider>_username = fields.Char(groups="base.group_system")
<provider>_password = fields.Char(groups="base.group_system")
<provider>_token = fields.Char(groups="base.group_system", copy=False)
<provider>_token_expiry = fields.Datetime(groups="base.group_system", copy=False)

# In request class:
def _get_token(self):
    carrier = self.carrier
    if carrier.<provider>_token and carrier.<provider>_token_expiry:
        if fields.Datetime.now() < carrier.<provider>_token_expiry:
            return carrier.<provider>_token
    # Login
    resp = self.session.post(self.base_url + '/login', json={
        'usuario': carrier.<provider>_username,
        'password': carrier.<provider>_password,
    }, timeout=self.timeout)
    data = resp.json()
    token = data.get('token') or data.get('access_token')
    expires_in = data.get('expires_in', 1800)
    expiry = fields.Datetime.now() + timedelta(seconds=max(expires_in - 60, 60))
    carrier.write({'<provider>_token': token, '<provider>_token_expiry': expiry})
    return token

def _invalidate_token(self):
    self.carrier.write({'<provider>_token': False, '<provider>_token_expiry': False})

def _send_request(self, path, data, retry_auth=True):
    token = self._get_token()
    headers = {'Authorization': 'Bearer %s' % token, 'Content-Type': 'application/json'}
    resp = self.session.post(self.base_url + path, json=data, headers=headers, timeout=self.timeout)
    result = resp.json()
    # Retry once on auth expiry
    if retry_auth and self._is_auth_error(result):
        self._invalidate_token()
        return self._send_request(path, data, retry_auth=False)
    return result

def _is_auth_error(self, result):
    """Detect auth expiry in any response format (dict or list)."""
    if isinstance(result, dict):
        code = result.get('codigo_error') or result.get('CODIGO_ERROR')
        if str(code) == '1':
            return True
    if isinstance(result, list):
        return any(str(item.get('codigo_error', '')) == '1' for item in result)
    return False
```

### Auth Pattern Summary Table

| Type | Example | Cache | Retry | Complexity |
|------|---------|-------|-------|------------|
| Embedded in payload | GLS (UID in XML) | No | No | Low |
| HTTP Basic Auth | Correos Express | No | No | Low |
| API Key (Header) | Generic REST | No | No | Low |
| OAuth2 (password grant) | SEUR ATLAS | Yes (carrier fields) | No | Medium |
| Session token + login | Enlaza GTS | Yes (carrier fields) | Yes (on error code) | Medium |
| SOAP with credentials | GLS ASM | No | No | High |

---

### SOAP with raw requests (GLS ASM)

For legacy SOAP APIs, avoid zeep/suds — use `requests` with XML templates:
```python
import xml.etree.ElementTree as ET
from xml.sax.saxutils import escape

def _build_soap_envelope(self, method, params):
    body = ''.join(
        '<v1:{k}>{v}</v1:{k}>'.format(k=k, v=escape(str(v)))
        for k, v in params.items()
    )
    return (
        '<?xml version="1.0" encoding="UTF-8"?>'
        '<soapenv:Envelope xmlns:soapenv="...">'
        '<soapenv:Body><v1:{method}>{body}</v1:{method}>'
        '</soapenv:Body></soapenv:Envelope>'
    ).format(method=method, body=body)

def _send_soap(self, method, params):
    xml = self._build_soap_envelope(method, params)
    res = requests.post(self.url, data=xml, headers={
        'Content-Type': 'text/xml; charset=utf-8',
        'SOAPAction': method,
    }, timeout=60)
    return ET.fromstring(res.content)
```

---

## Standard Helper Patterns

These helpers appear in virtually every carrier implementation:

### Phone Formatting
```python
@staticmethod
def _<prefix>_format_phone(phone):
    """Format phone: +→00, remove spaces/dashes, max 15 chars."""
    if not phone:
        return ""
    return phone.replace("+", "00").replace(" ", "").replace("-", "")[:15]
```

### Address Sanitization (with unidecode)
```python
from unidecode import unidecode

@staticmethod
def _<prefix>_get_streets(partner):
    """Join street + street2, remove accents."""
    parts = []
    if partner.street:
        parts.append(unidecode(partner.street))
    if partner.street2:
        parts.append(unidecode(partner.street2))
    return " ".join(parts)
```

### National vs International Detection
```python
sender = picking.picking_type_id.warehouse_id.partner_id
national = partner.country_id.code == sender.country_id.code
# Use national CP field or international CP field accordingly
```

---

## Error Handling: Per-Endpoint Patterns

Carriers often use **different error formats per endpoint**. Handle each separately:

```python
# Correos Express example — 3 different error formats:
def _check_shipment_error(self, result):
    code = result.get("codigoRetorno")  # Number, 0=OK
    if code and code != 0:
        raise UserError(...)

def _check_label_error(self, result):
    code = result.get("codErr")  # Number, 0=OK
    if code and code != 0:
        raise UserError(...)

def _check_tracking_error(self, result):
    code = result.get("error")  # Number, 0=OK
    if code and code != 0:
        _logger.warning(...)  # Don't raise, just log
```

**Rule:** Tracking errors should **log warnings**, not raise UserError (avoid blocking cron jobs).

---

## JSON Payload Patterns

### Flat Structure (Correos Express)
All fields at root level:
```python
payload = {
    "codRte": "...", "nomRte": "...", "dirRte": "...",
    "codDest": "...", "nomDest": "...", "dirDest": "...",
    "numBultos": "1", "kilos": "1.000", "producto": "63",
}
```

### Nested Structure (SEUR ATLAS)
Grouped by entity:
```python
payload = {
    "sender": {
        "name": "...",
        "address": {"streetName": "...", "cityName": "...", "postalCode": "..."},
    },
    "receiver": {
        "name": "...",
        "address": {"streetName": "...", "cityName": "...", "postalCode": "..."},
    },
    "parcels": [{"weight": 1.0, "height": 10, "length": 20, "width": 15}],
}
```

---

## Response Key Casing Inconsistency

Some carriers use **different casing per endpoint**:
- Endpoint A: `resultado`, `numero_envio`, `codigo_error` (lowercase)
- Endpoint B: `RESULTADO`, `ETIQUETA`, `CODIGO_ERROR` (UPPERCASE)
- Endpoint C: Mix of both

**Rule:** Each request class method must parse its own response format. Never assume uniform casing.

```python
# Good: per-method parsing
def create_shipment(self, vals):
    result = self._send_request(self.SHIPMENT_PATH, {"DOCUMENTAR_ENVIO": [vals]})
    if isinstance(result, list):
        result = result[0]
    if result.get("resultado") == "ERROR":  # lowercase
        raise UserError(result.get("mensaje", ""))
    return {"tracking": result.get("numero_envio", "")}

def get_label(self, client, center, expedition, fmt):
    result = self._send_request(self.LABEL_PATH, {"ETIQUETA": [...]})
    if isinstance(result, list):
        result = result[0]
    if result.get("RESULTADO") == "ERROR":  # UPPERCASE
        raise UserError(result.get("MENSAJE", ""))
    return {"label": result.get("ETIQUETA", "")}
```

---

## Multi-Reference Shipments

Some carriers return **multiple identifiers** per shipment, each with a different purpose:

| Reference | Odoo Field | Purpose |
|-----------|-----------|---------|
| Primary (expedition/tracking) | `carrier_tracking_ref` (standard) | Main tracking reference |
| Secondary (barcode) | `<provider>_public_tracking_ref` | Public tracking URL |
| Tertiary (admission code) | `<provider>_admission_code` | Label reprint, API queries |
| Locator | `<provider>_locator` | Customer-facing locator |
| Pickup code | `<provider>_pickup_code` | Associated pickup |

**Pattern:** Store the primary in `carrier_tracking_ref`, create provider-specific fields for the rest:
```python
# In stock_picking.py:
class StockPicking(models.Model):
    _inherit = 'stock.picking'
    <provider>_admission_code = fields.Char(copy=False, readonly=True)
    <provider>_locator = fields.Char(copy=False, readonly=True)
    <provider>_pickup_code = fields.Char(copy=False, readonly=True)
```

**In send_shipping:**
```python
picking.carrier_tracking_ref = response['tracking_number']  # primary
picking.<provider>_admission_code = response.get('admission_code', '')
picking.<provider>_locator = response.get('locator', '')
```

---

## API Version Parameters

Some carriers offer versioned endpoints where higher versions return more detail:

```python
# Always use the highest available version
payload = {
    "VERSION": 6,  # v6 = all fields; v1 = basic only
    "DETALLE_EXPEDICION": [{
        "CLIENTE": client,
        "CENTRO": center,
        "EXPE_NUMERO": expedition_number,
    }],
}
```

**Gotcha:** Fields that only exist in higher versions (e.g., GPS coordinates, amounts, package details) will be missing in v1 responses. Always check the API docs for which version includes which fields.

---

## Error Codes at Scale

For carriers with many endpoints and error codes (e.g., Enlaza: ~220 codes across 8 endpoints), organize error dicts per endpoint with a cascading lookup helper:

```python
# In <provider>_master_data.py:

SHIPMENT_VALIDATION_ERRORS = {
    "1": "Authentication required",
    "2": "Shipment already exists",
    # ... validation codes (1-99)
}

SHIPMENT_BUSINESS_ERRORS = {
    "1001": "Incorrect origin client",
    "1003": "Recipient name required",
    # ... business codes (1000+)
}

CANCEL_ERROR_CODES = {
    "1": "Authentication required",
    "3": "Expedition number required",
    # ... per-endpoint codes
}

LABEL_ERROR_CODES = { ... }
TRACKING_ERROR_CODES = { ... }
PICKUP_ERROR_CODES = { ... }
MANIFEST_ERROR_CODES = { ... }
POD_ERROR_CODES = { ... }
IMAGE_ERROR_CODES = { ... }


def get_shipment_error(code):
    """Cascading lookup across validation + business dicts."""
    code_str = str(code)
    return (
        SHIPMENT_VALIDATION_ERRORS.get(code_str)
        or SHIPMENT_BUSINESS_ERRORS.get(code_str)
        or "Unknown error (code %s)" % code_str
    )
```

---

## Extended Features (Beyond 4 Mandatory Methods)

For carriers with >4 endpoints, organize `delivery_carrier.py` by section:

```python
# delivery_carrier.py layout:
# 1. Rate (mandatory) — <provider>_rate_shipment()
# 2. Send (mandatory) — <provider>_send_shipping()
# 3. Tracking (mandatory) — <provider>_get_tracking_link(), <provider>_tracking_state_update()
# 4. Cancel (mandatory) — <provider>_cancel_shipment()
# 5. Labels (optional) — <provider>_get_label()
# 6. PODs (optional) — <provider>_get_pod()
# 7. Pickups (optional) — <provider>_create_pickup()
# 8. Manifests (optional) — <provider>_get_manifest()
# 9. Images (optional) — <provider>_upload_image()
# 10. Joint Ops (optional) — <provider>_joint_delivery()
```

### POD (Proof of Delivery) Download

```python
def <provider>_get_pod(self, picking):
    """Download proof of delivery and attach to picking."""
    if not picking.carrier_tracking_ref:
        raise UserError(_("No tracking reference on this picking."))
    request = self._get_<provider>()
    pods = request.download_pod(picking.carrier_tracking_ref)
    if not pods:
        raise UserError(_("No proof of delivery available."))
    for pod in pods:
        self.env['ir.attachment'].create({
            'name': pod.get('name', 'pod_%s.pdf' % picking.carrier_tracking_ref),
            'datas': base64.b64encode(pod['bytes']),
            'res_model': 'stock.picking',
            'res_id': picking.id,
            'mimetype': 'application/pdf',
        })
    picking.message_post(body=_("POD downloaded (%d file(s)).", len(pods)))
```

**Button on stock.picking:**
```xml
<button name="<provider>_download_pod" string="Download POD" type="object"
        icon="fa-file-pdf-o"
        invisible="delivery_type != '<provider>' or not carrier_tracking_ref
                   or delivery_generic_state != 'delivered'"/>
```

### Pickup Creation

```python
def <provider>_create_pickup(self, picking, pickup_date=None):
    """Create a pickup request with the carrier."""
    request = self._get_<provider>()
    sender = picking.picking_type_id.warehouse_id.partner_id or picking.company_id.partner_id
    vals = {
        'CLIENT': self.<provider>_client_code,
        'CENTER': self.<provider>_center_code,
        'NAME': sender.name,
        'ADDRESS': self._<provider>_format_address(sender)[:60],
        'CITY': sender.city,
        'ZIP': sender.zip,
        'COUNTRY': sender.country_id.code or 'ES',
        'DATE': pickup_date or fields.Date.context_today(self).strftime('%d/%m/%Y'),
        'PACKAGES': picking.number_of_packages or 1,
    }
    result = request.create_pickup(vals)
    if result.get('pickup_code'):
        picking.<provider>_pickup_code = result['pickup_code']
        picking.message_post(body=_("Pickup created: %s", result['pickup_code']))
    return result.get('pickup_code', '')
```

### Manifest Generation

```python
def <provider>_get_manifest(self, pickup_code):
    """Download manifest PDF for a pickup."""
    request = self._get_<provider>()
    pdf_bytes = request.get_manifest(
        self.<provider>_client_code, self.<provider>_center_code, pickup_code
    )
    if not pdf_bytes:
        raise UserError(_("Could not generate manifest."))
    return pdf_bytes  # Caller creates attachment or returns to wizard
```

### Image Upload

```python
def <provider>_upload_image(self, picking, image_data, image_format='jpg'):
    """Upload an image (e.g., delivery photo) to the carrier for this shipment."""
    if not picking.carrier_tracking_ref:
        raise UserError(_("No tracking reference on this picking."))
    request = self._get_<provider>()
    request.upload_image(
        entity='EXPEDITION',
        number=picking.carrier_tracking_ref,
        images=[{'FORMAT': image_format.upper(), 'BYTES': image_data}],
    )
    picking.message_post(body=_("Image uploaded to %s.", self.name))
```

### stock.picking Buttons for Extended Features

```xml
<!-- After cancel_shipment button -->
<button name="<provider>_get_label" string="Reprint Label" type="object"
        class="oe_highlight" icon="fa-print"
        invisible="delivery_type != '<provider>' or not carrier_tracking_ref"/>
<button name="<provider>_update_tracking" string="Update Tracking" type="object"
        icon="fa-refresh"
        invisible="delivery_type != '<provider>' or not carrier_tracking_ref"/>
<button name="<provider>_download_pod" string="Download POD" type="object"
        icon="fa-file-pdf-o"
        invisible="delivery_type != '<provider>' or not carrier_tracking_ref
                   or delivery_generic_state != 'delivered'"/>
<button name="<provider>_request_pickup" string="Request Pickup" type="object"
        icon="fa-truck"
        invisible="delivery_type != '<provider>' or not carrier_tracking_ref
                   or <provider>_pickup_code"/>
```
