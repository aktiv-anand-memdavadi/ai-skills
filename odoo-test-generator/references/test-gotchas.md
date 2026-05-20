# Test-Specific Gotchas

Gotchas specific to test generation. For version-specific API gotchas (name_get, `<tree>`, search `<group>`, etc.), see `/odoo-version-api-reference` → `references/gotchas.md` (48 entries).

---

## v18 (Production-Validated on 17+ modules)

### 1. **`sale.order.line.tax_id` is Many2many**

**Trigger:** Writing to `tax_id` on SOL in any test
**Error:** Using plain `int` assignment
**Fix:** Use `Command.set([id])`, not plain int

### 2. **`Form()` enforces invisible modifiers**

**Trigger:** Using `Form()` to set a field that depends on another field's visibility
**Error:** Setting invisible fields via Form raises error in v18
**Fix:** Call onchange directly instead of using `Form()`

### 3. **`product.composition` NOT NULL on `uom_id`**

**Trigger:** Creating `product.composition` test records
**Error:** Omitting `uom_id` field
**Fix:** Always include `uom_id` when creating product.composition records

### 4. **MO `action_confirm()` may not create SML**

**Trigger:** Testing manufacturing order confirmation
**Error:** Assuming stock.move.line is created automatically
**Fix:** Set `move.quantity` first before asserting on SML

### 5. **Stored computed fields need flush**

**Trigger:** Asserting on computed stored fields after direct ORM create (bypassing UI)
**Error:** Stale cache returns wrong value
**Fix:** Call `flush_all()` + `invalidate_recordset()` before assertion

### 6. **`-u module` requires installed module**

**Trigger:** Running tests on a module not yet installed
**Error:** Test runner fails silently
**Fix:** Use `-i` for first install, `-u` only for already-installed modules

### 7. **Docker port conflicts**

**Trigger:** Running tests inside a container with Odoo already serving
**Error:** Port 8069 already in use
**Fix:** Use `--xmlrpc-port=18199` and `--no-http` for test execution

### 8. **`account.account` has no `company_id`**

**Trigger:** Filtering accounts by company in test domains
**Error:** Field removed in v18
**Fix:** Don't filter `account.account` by `company_id`

### 9. **Computed stored fields don't trigger write() hooks**

**Trigger:** Testing custom write() hooks on compute/store/readonly=False fields (tax_id, tax_ids)
**Error:** Hook never fires because ORM computes without calling write()
**Fix:** Write with skip context + call hook explicitly

### 10. **Confirmed SO lines can't be unlinked**

**Trigger:** E2E tests that delete/filter SOL then call `action_confirm()`
**Error:** Unlink raises error on confirmed lines
**Fix:** Filter lines BEFORE calling `action_confirm()`

### 11. **Fiscal year dates**

**Trigger:** Any test that uses date ranges (reports, filters, periods)
**Error:** Hardcoding date ranges that don't match fiscal year
**Fix:** Use `compute_fiscalyear_dates()` to get correct boundaries

### 12. **JSON fields with `//` comments**

**Trigger:** Testing modules that allow user-editable JSON config with inline comments
**Error:** `json.loads()` fails on `//` comments
**Fix:** Strip comments before parsing: `re.sub(r'//.*', '', text)` then `json.loads()`

---

## v19

See [patterns/21-odoo-v19-gotchas.md](patterns/21-odoo-v19-gotchas.md) for v19-specific gotchas (15 entries).
