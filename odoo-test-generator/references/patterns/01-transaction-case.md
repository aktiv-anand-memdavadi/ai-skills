# 1. TransactionCase Patterns

### 1.1 Basic setUpClass Pattern

```python
from odoo import Command
from odoo.tests import tagged
from odoo.tests.common import TransactionCase


@tagged('post_install', '-at_install')
class TestMyModel(TransactionCase):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()

        # Disable mail tracking for performance
        cls.env = cls.env(context=dict(cls.env.context, **{
            'no_reset_password': True,
            'mail_create_nosubscribe': True,
            'mail_create_nolog': True,
            'tracking_disable': True,
        }))

        # Reference existing data
        cls.company = cls.env.ref('base.main_company')
        cls.currency = cls.env.ref('base.USD')

        # Create test data (shared across all tests in class)
        cls.partner = cls.env['res.partner'].create({
            'name': 'Test Partner',
            'email': 'test@example.com',
            'country_id': cls.env.ref('base.us').id,
        })
```

### 1.2 Inherited Common Class Pattern

Used when multiple test files need the same base data (from `account/tests/common.py`):

```python
class AccountTestInvoicingCommon(TransactionCase):

    @classmethod
    def setUpClass(cls, chart_template_ref=None):
        super().setUpClass()
        # Setup chart of accounts, taxes, etc.

    @classmethod
    def setup_company_data(cls, company_name, chart_template=None, **kwargs):
        """Create a complete company with accounting configuration."""
        company = cls.env['res.company'].create({
            'name': company_name, **kwargs
        })
        chart_template.try_loading(company=company, install_demo=False)
        return {
            'company': company,
            'currency': company.currency_id,
            'default_account_revenue': ...,
            'default_account_expense': ...,
            'default_tax_sale': ...,
            'default_tax_purchase': ...,
        }
```

### 1.3 Multi-Inheritance Common Pattern

From `sale/tests/common.py`:

```python
class SaleCommon(ProductCommon, SalesTeamCommon):
    """Combines product and sales team test data."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.pricelist = cls.env['product.pricelist'].create({
            'name': 'Test Pricelist',
        })
        cls.sale_order = cls.env['sale.order'].create({
            'partner_id': cls.partner.id,
            'pricelist_id': cls.pricelist.id,
        })
```
