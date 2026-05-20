# Odoo Tour Test Patterns Reference

Complete reference for creating end-to-end tour tests across Odoo versions 16-19.

---

## 1. Architecture Overview

Tour tests have two components:
1. **Python launcher** (HttpCase) - Sets up data, starts tour, verifies results
2. **JavaScript tour definition** - Defines UI steps executed in Chrome headless

```
Python Test (HttpCase)           JavaScript Tour
┌───────────────────┐            ┌──────────────────────┐
│ setUpClass()      │            │ registry.add("tour",{│
│   create data     │            │   url: "/web",       │
│                   │            │   steps: () => [     │
│ test_my_tour():   │──starts──> │     {trigger, run},  │
│   start_tour()    │            │     {trigger, run},  │
│                   │ <──done──  │   ]                  │
│   assert results  │            │ })                   │
└───────────────────┘            └──────────────────────┘
```

---

## 2. Python Tour Launcher

### Basic Pattern

```python
import odoo.tests
from odoo.tests import tagged, HttpCase


@tagged('post_install', '-at_install')
class TestMyTour(HttpCase):

    def test_my_feature_tour(self):
        """Test the complete user journey for <feature>."""
        # 1. Setup required data
        self.env['sale.order'].create({
            'partner_id': self.env.ref('base.res_partner_2').id,
            'order_line': [(0, 0, {
                'product_id': self.env.ref('product.product_product_4').id,
                'product_uom_qty': 1,
            })],
        })

        # 2. Run tour
        self.start_tour(
            '/web',                    # URL to open
            'my_module_feature_tour',  # Tour name (matches JS registration)
            login='admin',             # Login user
            timeout=180,               # Timeout in seconds
        )

        # 3. Verify post-tour state
        order = self.env['sale.order'].search([('state', '=', 'sale')], limit=1)
        self.assertTrue(order, "Sale order should be confirmed after tour")
```

### start_tour Parameters

```python
self.start_tour(
    url_path,           # str: URL to navigate to
    tour_name,          # str: Tour name matching JS registration
    step_delay=None,    # int: Delay between steps in ms (debug)
    login=None,         # str: User login (None = public)
    timeout=60,         # int: Max time in seconds
    cookies=None,       # dict: Extra cookies
    watch=False,        # bool: Watch mode (debug)
    # v18+:
    debug=False,        # bool: Enable debug logging
)
```

### Tour with Portal User

```python
def test_portal_tour(self):
    """Test portal user flow."""
    self.authenticate(self.portal_user.login, self.portal_user.login)
    self.start_tour(
        '/my/orders',
        'portal_order_tour',
        login=self.portal_user.login,
    )
```

### Tour with Pre-Authentication

```python
def test_public_tour(self):
    """Test public (unauthenticated) user flow."""
    self.start_tour(
        '/shop',
        'website_sale_shop_tour',
        login=None,  # No authentication
    )
```

---

## 3. JavaScript Tour Definition

### v16 Pattern (Legacy)

```javascript
odoo.define("my_module.tour_feature", function (require) {
    "use strict";

    var tour = require('web_tour.tour');

    tour.register("my_module_feature_tour", {
        url: "/web",
        test: true,
    }, [
        // Steps array
        {
            content: "Open the Sales menu",
            trigger: '.o_menu_apps .dropdown-toggle',
            run: 'click',
        },
        {
            content: "Click on Sales app",
            trigger: '.o_app[data-menu-xmlid="sale.sale_menu_root"]',
            run: 'click',
        },
        {
            content: "Wait for list view to load",
            trigger: '.o_list_view .o_data_row:first',
            run: function () {}, // Just wait, no action
        },
    ]);
});
```

### v17 Pattern (Modern)

```javascript
/** @odoo-module **/

import { registry } from "@web/core/registry";

registry.category("web_tour.tours").add("my_module_feature_tour", {
    test: true,
    url: "/web",
    steps: () => [
        {
            content: "Open the Sales menu",
            trigger: '.o_menu_apps .dropdown-toggle',
            run: 'click',
        },
        {
            content: "Click on Sales app",
            trigger: '.o_app[data-menu-xmlid="sale.sale_menu_root"]',
            run: 'click',
        },
        {
            content: "Wait for list view to load",
            trigger: '.o_list_view .o_data_row:first',
        },
    ],
});
```

### v18 Pattern (Enhanced)

```javascript
/** @odoo-module **/

import { registry } from "@web/core/registry";

registry.category("web_tour.tours").add("my_module_feature_tour", {
    url: "/web",
    steps: () => [
        {
            content: "Open the Sales menu",
            trigger: '.o_menu_apps .dropdown-toggle',
            run: 'click',
        },
        {
            content: "Click on Sales app",
            trigger: '.o_app[data-menu-xmlid="sale.sale_menu_root"]',
            run: 'click',
        },
        {
            content: "Wait for list view to load",
            trigger: '.o_list_view .o_data_row:first',
            timeout: 10000,  // v18: explicit timeout per step
        },
    ],
});
```

---

## 4. Tour Step Reference

### Required Properties

| Property | Type | Description |
|----------|------|-------------|
| `trigger` | `string` | CSS selector for the target element |

### Common Properties

| Property | Type | Default | Description |
|----------|------|---------|-------------|
| `content` | `string` | `""` | Description shown in tooltip |
| `run` | `string\|function\|false` | `false` | Action: `'click'`, `'text ...'`, custom function |
| `extra_trigger` | `string` | - | Additional CSS selector that must exist |
| `alt_trigger` | `string` | - | Alternative trigger if main not found |
| `in_modal` | `boolean` | `false` | Step is inside a modal dialog |
| `position` | `string` | `'auto'` | Tooltip: `'top'`, `'bottom'`, `'left'`, `'right'` |
| `timeout` | `number` | - | Step-specific timeout in ms (v18: max 60000) |

### v18-Only Properties

| Property | Type | Description |
|----------|------|-------------|
| `pause` | `boolean` | Pause tour for debugging |
| `break` | `boolean` | Breakpoint for debugging |
| `isActive` | `string[]` | Conditions for step activation |
| `expectUnloadPage` | `boolean` | Expect page reload after this step |
| `skip_trigger` | `string` | Skip this step if element found |
| `debugHelp` | `string` | Debug help message |

---

## 5. Common Step Patterns

### Click a Button

```javascript
{
    content: "Click Confirm button",
    trigger: 'button[name="action_confirm"]',
    run: 'click',
}
```

### Click a Menu Item

```javascript
{
    content: "Open Sales app",
    trigger: '.o_app[data-menu-xmlid="sale.sale_menu_root"]',
    run: 'click',
}
```

### Type Text in a Field

```javascript
{
    content: "Type partner name",
    trigger: '.o_field_widget[name="partner_id"] input',
    run: 'text Test Partner',
}
```

### Select from Dropdown

```javascript
// Open dropdown
{
    content: "Open partner dropdown",
    trigger: '.o_field_widget[name="partner_id"] input',
    run: 'click',
},
// Select option
{
    content: "Select partner from dropdown",
    trigger: '.o_field_widget[name="partner_id"] .dropdown-item:contains("Test Partner")',
    run: 'click',
}
```

### Select from Status Bar

```javascript
{
    content: "Set state to In Progress",
    trigger: '.o_statusbar_status button:contains("In Progress")',
    run: 'click',
}
```

### Wait for Element (No Action)

```javascript
{
    content: "Wait for the form to load",
    trigger: '.o_form_view .o_form_sheet',
    // No run = just wait for element
}
```

### Click Inside a Modal

```javascript
{
    content: "Confirm the dialog",
    trigger: '.modal-footer .btn-primary',
    in_modal: true,
    run: 'click',
}
```

### Interact with One2many

```javascript
// Click "Add a line" in one2many
{
    content: "Add a new order line",
    trigger: '.o_field_x2many_list .o_field_x2many_list_row_add a',
    run: 'click',
},
// Fill field in the new line
{
    content: "Set product on new line",
    trigger: '.o_field_widget[name="product_id"] input',
    run: 'text Test Product',
},
{
    content: "Select product from dropdown",
    trigger: '.o_field_widget[name="product_id"] .dropdown-item:first',
    run: 'click',
}
```

### Navigate via Breadcrumb

```javascript
{
    content: "Go back to list view",
    trigger: '.o_control_panel .breadcrumb-item:first a',
    run: 'click',
}
```

### Create New Record

```javascript
{
    content: "Click Create button",
    trigger: '.o_list_button_add, .o_form_button_create',
    run: 'click',
}
```

### Use Chatter

```javascript
// Send a message
{
    content: "Click Send message",
    trigger: '.o_ChatterTopbar_buttonSendMessage',
    run: 'click',
},
{
    content: "Type message",
    trigger: '.o_ComposerTextInput_textarea',
    run: 'text This is a test message',
},
{
    content: "Send message",
    trigger: '.o_Composer_buttonSend',
    run: 'click',
}
```

### Extra Trigger (Wait for Condition)

```javascript
{
    content: "Click save when form is valid",
    trigger: '.o_form_button_save',
    extra_trigger: '.o_field_widget[name="name"]:not(.o_field_empty)',
    run: 'click',
}
```

---

## 6. Tour Helper Patterns (v17+)

### Reusable Step Functions

```javascript
/** @odoo-module **/

// helpers/tour_helpers.js
export function openApp(appName, menuXmlId) {
    return [
        {
            content: `Open ${appName} app`,
            trigger: '.o_menu_apps .dropdown-toggle',
            run: 'click',
        },
        {
            content: `Click on ${appName}`,
            trigger: `.o_app[data-menu-xmlid="${menuXmlId}"]`,
            run: 'click',
        },
    ];
}

export function createNewRecord() {
    return {
        content: "Create new record",
        trigger: '.o_list_button_add',
        run: 'click',
    };
}

export function saveRecord() {
    return {
        content: "Save the record",
        trigger: '.o_form_button_save',
        run: 'click',
    };
}

export function confirmDialog() {
    return {
        content: "Confirm dialog",
        trigger: '.modal-footer .btn-primary',
        in_modal: true,
        run: 'click',
    };
}
```

### Using Helpers in Tours

```javascript
import { registry } from "@web/core/registry";
import { openApp, createNewRecord, saveRecord } from "./helpers/tour_helpers";

registry.category("web_tour.tours").add("my_full_tour", {
    url: "/web",
    steps: () => [
        ...openApp("Sales", "sale.sale_menu_root"),
        createNewRecord(),
        {
            content: "Set partner",
            trigger: '.o_field_widget[name="partner_id"] input',
            run: 'text Test Partner',
        },
        saveRecord(),
    ].flat(),  // .flat() needed when spreading arrays
});
```

---

## 7. Manifest Assets Declaration

### v16

```python
'assets': {
    'web.assets_tests': [
        'my_module/static/tests/tours/my_tour.js',
    ],
},
```

### v17-v18

```python
'assets': {
    'web.assets_tests': [
        'my_module/static/tests/tours/**/*',
    ],
},
```

### v18 (Hoot Component Tests)

```python
'assets': {
    # Tours (run via HttpCase)
    'web.assets_tests': [
        'my_module/static/tests/tours/**/*',
    ],
    # Unit tests (run via Hoot)
    'web.assets_unit_tests': [
        'my_module/static/tests/**/*.test.js',
    ],
},
```

---

## 8. File Organization

```
my_module/
├── static/
│   └── tests/
│       ├── tours/
│       │   ├── my_feature_tour.js      # Tour definition
│       │   └── helpers/
│       │       └── tour_helpers.js     # Reusable step helpers
│       └── components/                 # v18: Hoot component tests
│           └── my_widget.test.js
└── tests/
    ├── __init__.py
    ├── common.py                       # Shared Python test data
    └── test_tour.py                    # Python tour launchers
```

---

## 9. Debugging Tours

### Python Side

```python
# Run with increased timeout
self.start_tour('/web', 'my_tour', login='admin', timeout=600)

# Run with step delay (slower, easier to watch)
self.start_tour('/web', 'my_tour', login='admin', step_delay=1000)

# v18: Enable debug mode
self.start_tour('/web', 'my_tour', login='admin', debug=True)
```

### JavaScript Side (v18)

```javascript
// Pause at a specific step
{
    content: "Debug: pause here",
    trigger: '.some_element',
    pause: true,  // Tour pauses, inspect browser state
},

// Break at a specific step
{
    content: "Debug: breakpoint",
    trigger: '.some_element',
    break: true,  // Stops execution like a debugger breakpoint
},
```

### Running Manually

```bash
# Run with verbose output
./odoo-bin -d testdb --test-tags /my_module:TestMyTour.test_my_feature_tour \
    -u my_module --stop-after-init --log-level=test
```

---

## 10. Common CSS Selectors

### Odoo UI Elements

| Element | Selector |
|---------|----------|
| App menu toggle | `.o_menu_apps .dropdown-toggle` |
| Specific app | `.o_app[data-menu-xmlid="module.menu_id"]` |
| Create button (list) | `.o_list_button_add` |
| Save button (form) | `.o_form_button_save` |
| Edit button | `.o_form_button_edit` |
| Discard button | `.o_form_button_cancel` |
| Breadcrumb | `.o_control_panel .breadcrumb-item` |
| Status bar button | `.o_statusbar_status button` |
| Kanban card | `.o_kanban_record` |
| List row | `.o_data_row` |
| Form sheet | `.o_form_sheet` |
| Notebook tab | `.o_notebook .nav-link` |
| Modal confirm | `.modal-footer .btn-primary` |
| Modal cancel | `.modal-footer .btn-secondary` |
| Many2one input | `.o_field_widget[name="field_name"] input` |
| Many2one dropdown | `.o_field_widget[name="field_name"] .dropdown-item` |
| One2many add line | `.o_field_x2many_list_row_add a` |
| Chatter send | `.o_ChatterTopbar_buttonSendMessage` |
| Chatter log note | `.o_ChatterTopbar_buttonLogNote` |
| Search input | `.o_searchview_input` |
| Search facet | `.o_searchview .o_facet_values` |

### Field Widgets

| Field Type | Read Selector | Edit Selector |
|-----------|---------------|---------------|
| Char | `.o_field_char` | `.o_field_char input` |
| Integer | `.o_field_integer` | `.o_field_integer input` |
| Float | `.o_field_float` | `.o_field_float input` |
| Selection | `.o_field_selection` | `.o_field_selection select` |
| Boolean | `.o_field_boolean` | `.o_field_boolean input[type="checkbox"]` |
| Many2one | `.o_field_many2one` | `.o_field_many2one input` |
| Date | `.o_field_date` | `.o_field_date input` |
| Text | `.o_field_text` | `.o_field_text textarea` |
| Html | `.o_field_html` | `.o_field_html .odoo-editor-editable` |
