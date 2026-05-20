# Naming & Refactoring Rules

## File and Directory Naming
- CE modules: `/dynapps/dynapps-odoo-ce/<new_module>`
- EE modules: `/dynapps/dynapps-odoo-ee/<new_module>`

## Code Refactoring Scope
Search and replace in: XML Views, Python Code, Security CSV, Translations (.po)

## Naming Cleanup (Critical)

### Database Models
**ELIMINATE `indaws` from model names. DO NOT use `dynapps` unless strictly necessary.**
Use functional/contextual names:
- `indaws.stock.picking` → `stock.process.picking`
- NOT `dynapps.stock.picking`

### Views and XML IDs
**ELIMINATE `indaws`. DO NOT use `dynapps`. Use descriptive names.**
- `view_indaws_partner_form` → `view_partner_form_stock_extension`

### Literals, Licenses, Names
**ELIMINATE all forms of `indaws`** (inDAWs, Indaws, inDAWS).
Replace with `Dynapps` (titles) or `dynapps` (code).

## DO
- Always analyze module completely before refactoring
- Use upgrade-util library functions for migrations
- Test migration scripts in staging before production
- Document complex migrations in script comments
- Keep old module installed until migration verified
- Use descriptive, functional names for models/views

## DON'T
- Never delete old modules before successful migration
- Never use direct SQL without checking table/column existence
- Never leave `indaws` references in refactored code
- Never use `dynapps` in model names unless absolutely necessary
- Never skip referential integrity checks
- Never forget to update `upgrade.py` central script

## Validation Checklist
- [ ] New module directory in correct target path
- [ ] All `indaws` references replaced
- [ ] Model names cleaned (no `indaws`, minimal `dynapps`)
- [ ] XML IDs follow new convention
- [ ] `__manifest__.py` updated
- [ ] Migration script created + uses upgrade-util
- [ ] Central `upgrade.py` imports new migration
- [ ] Python/XML/CSV syntax validated

## Success Criteria
- Refactored module installs without errors
- No `indaws` references remain
- Migration script renames module + data correctly
- Referential integrity maintained
- Views, actions, menus, security all work
- Translations updated

## Examples

### Simple: Module Rename (`indaws_api`)
1. Analyze → 2. Plan `dynapps_api` → 3. Copy + replace → 4. Create migration → 5. Update upgrade.py

### Complex: Custom Models (`indaws_inventory`)
1. Analyze (custom `indaws.stock.picking`) → 2. Rename to functional (`stock.process.picking`) → 3. Refactor + rename_model + rename_xmlid + field mapping → 4. Document complex migrations
