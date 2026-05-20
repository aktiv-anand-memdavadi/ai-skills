# Access Rights in Odoo Studio

## Access Control Lists (ir.model.access)

### What They Control
- Per-model CRUD permissions (Create, Read, Update, Delete)
- Applied per security group
- A user without any ACL granting read access to a model cannot see its records at all

### Navigation
- Studio: select model > Access Rights icon (shield) in the top bar
- Settings > Technical > Security > Access Rights

### Default ACLs for Studio Models
When Studio creates a new model, it sets:
- **Administration / Settings group:** Full CRUD
- **Internal User group:** Create, Read, Update (no Delete)
- Adjust as needed for the client's requirements

### Creating / Modifying ACLs
1. Navigate to Settings > Technical > Security > Access Rights
2. Click "New"
3. Set the Model, Group, and CRUD checkboxes
4. Save

### Common Patterns

| Scenario | Group | C | R | U | D |
|----------|-------|---|---|---|---|
| Full access for managers | sales_team.group_sale_manager | x | x | x | x |
| Read-only for basic users | base.group_user | | x | | |
| Create + read for salespeople | sales_team.group_sale_salesman | x | x | | |
| No access (hidden model) | (no ACL record) | | | | |

## Record Rules (ir.rule)

### What They Control
- Row-level access: which specific records a user can access
- Applied via domain expressions evaluated per-record
- Can be global (apply to all users) or group-specific

### Navigation
Settings > Technical > Security > Record Rules

### Creating a Record Rule
1. Navigate to Settings > Technical > Security > Record Rules
2. Click "New"
3. Set the Name, Model, and Groups (leave empty for global rule)
4. Set the Domain Filter (the condition that must be True for access)
5. Set CRUD checkboxes (which operations this rule applies to)
6. Save

### Global vs Group Rules
- **Global rules** (no group specified): combined with AND — all global rules must pass
- **Group rules** (group specified): combined with OR within the same group, AND across groups
- A user must satisfy ALL global rules AND at least ONE group rule (if any exist for that group)

### Common Record Rule Domains

**Own records only:**
```python
[('create_uid', '=', user.id)]
```

**Own records or team records:**
```python
['|', ('user_id', '=', user.id), ('team_id.member_ids', 'in', [user.id])]
```

**Multi-company rule:**
```python
['|', ('company_id', '=', False), ('company_id', 'in', company_ids)]
```

**Manager sees all, salesperson sees own:**
Create two rules:
- Rule 1: Group = Sales Manager, Domain = `[(1, '=', 1)]` (always true)
- Rule 2: Group = Salesperson, Domain = `[('user_id', '=', user.id)]`

**Department-based access:**
```python
[('department_id', '=', user.employee_id.department_id.id)]
```

**Date-range visibility (current year only):**
```python
[('date', '>=', time.strftime('%Y-01-01'))]
```

### Available Variables in Domain
- `user` — current user (res.users browse record)
- `company_ids` — list of current user's company IDs
- `company_id` — current user's active company ID
- `time` — Python time module
- `datetime` — Python datetime module

## Field-Level Access

### Using Groups Attribute
Restrict field visibility to specific security groups by setting the `groups` attribute:

In Studio's view editor or XML resource editor:
```xml
<field name="x_studio_internal_cost" groups="account.group_account_manager"/>
```

### Common Group XML IDs

| Group | XML ID |
|-------|--------|
| Internal User | base.group_user |
| Admin / Settings | base.group_system |
| Portal User | base.group_portal |
| Public User | base.group_public |
| Sales / User | sales_team.group_sale_salesman |
| Sales / Manager | sales_team.group_sale_manager |
| Invoicing / User | account.group_account_invoice |
| Invoicing / Manager | account.group_account_manager |
| Inventory / User | stock.group_stock_user |
| Inventory / Manager | stock.group_stock_manager |
| Purchase / User | purchase.group_purchase_user |
| Purchase / Manager | purchase.group_purchase_manager |
| Project / User | project.group_project_user |
| Project / Manager | project.group_project_manager |
| HR / Officer | hr.group_hr_user |
| HR / Manager | hr.group_hr_manager |
| Multi-Company | base.group_multi_company |
| Technical Features | base.group_no_one |

## Studio Approval Rules (v16+)

### What They Are
Button-level approval workflows: require one or more users to approve before a button action executes.

### How to Set Up
1. Open Studio on the model
2. Click a button (e.g., "Confirm" on a sale order)
3. In button properties, enable "Approval"
4. Configure:
   - **Approval group:** which security group's members can approve
   - **Minimum approvals:** how many users must approve
   - **Exclusive user:** approver cannot be the document creator
   - **Approval message:** message displayed when requesting approval

### Multi-Step Approvals (Up to 9 Steps)
Chain multiple approval rules on the same button using the `notification_order` field (Step 1 through Step 9):
- Step 1: Sales Manager must approve
- Step 2: Finance Manager must approve (only notified after Step 1 completes)
- All steps must complete before the button action executes

### Conditional Approvals (Domain-Based)
Approval rules support a `domain` field — rules only apply to records matching the domain:
- Example: require approval only when `amount_total > 10000`
- The domain is evaluated per-record at approval time
- Records not matching the domain skip that rule automatically

### Approval Delegation (v18)
- Approvers can delegate their approval to another user
- Set `date_to` for temporary delegation (auto-expires)
- Delegated approval counts toward the original group's requirement
- Full audit trail: tracks who delegated and when

### Additional Approval Features
- **Exclusive user:** When enabled, a user who approves one rule cannot approve another rule for the same record (separation of duties)
- **Users to notify:** Separate from approvers — stakeholders who receive internal notes when approvals are granted/rejected
- **Approval entries:** Per-rule-per-record (SQL unique constraint `unique(rule_id, model, res_id)`)
- **Auto-reset:** For Sale Orders, Account Moves, and Purchase Orders, Studio auto-creates automations to reset approval entries when records return to draft
- **Group-based OR user-based:** Rules can require specific users (`approver_ids`) or an entire security group (`approval_group_id`)

### Limitations
- Approval rules only work on buttons, not on record state changes triggered by code
- **Cannot place approval rules on `create`, `write`, or `unlink` methods** — explicit ValidationError in source code
- The approval flow is sequential (Step 1 → Step 2 → ...), not conditional branching
- Rules with existing approval entries cannot be modified (must archive and recreate)

## Creating Security Groups in Studio

### Navigation
Settings > Technical > Security > Groups

### Steps
1. Click "New"
2. Set Name (e.g., "Custom Approval Manager")
3. Set Application (category) — use an existing category or create one
4. Set Implied Groups (inherited permissions) — e.g., imply "Internal User" so the group inherits basic access
5. Add users to the group
6. Save

### Using the Group
Once created, reference the group in:
- ACLs (ir.model.access) for model-level permissions
- Record rules (ir.rule) for row-level permissions
- Field `groups` attribute for field-level visibility
- Studio approval rules

### Group Inheritance
- Groups can imply other groups (inheritance chain)
- Example: "Sales Manager" implies "Salesperson" implies "Internal User"
- A user in "Sales Manager" automatically has all permissions of "Salesperson" and "Internal User"
- Use implied groups to build a permission hierarchy

## Tips

- Test record rules by logging in as a user in the target group — admin users bypass most record rules
- Use the "Technical Features" group (base.group_no_one) to hide advanced fields from non-technical users
- Record rule domains must reference stored fields — using non-stored computed fields in domains causes errors
- For debugging access issues: enable developer mode > Settings > Technical > Security > Access Rights/Record Rules > check which rules apply to the model
- Studio-created record rules are tracked via studio.mixin — they appear in the studio_customization module export
