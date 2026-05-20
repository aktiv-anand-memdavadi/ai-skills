# Record Rule Domain Expressions — Ready for Studio

Paste these domain expressions into the Domain Filter field when creating record rules at Settings > Technical > Security > Record Rules.

---

## 1. Own Records Only

**Use case:** Users can only see records they created.
```python
[('create_uid', '=', user.id)]
```

**Variant — own records by assigned user:**
```python
[('user_id', '=', user.id)]
```

## 2. Own Records or Team Records

**Use case:** Users see their own records plus records assigned to their sales team.
```python
['|',
    ('user_id', '=', user.id),
    ('team_id.member_ids', 'in', [user.id])
]
```

**Variant — include unassigned records:**
```python
['|', '|',
    ('user_id', '=', user.id),
    ('user_id', '=', False),
    ('team_id.member_ids', 'in', [user.id])
]
```

## 3. Multi-Company Rule

**Use case:** Users only see records belonging to their active companies (or records with no company set).
```python
['|',
    ('company_id', '=', False),
    ('company_id', 'in', company_ids)
]
```

## 4. Manager Sees All, User Sees Own

**Use case:** Two separate rules — managers have unrestricted access, regular users see only their own.

**Rule 1 — For Managers group (e.g., sales_team.group_sale_manager):**
```python
[(1, '=', 1)]
```

**Rule 2 — For Users group (e.g., sales_team.group_sale_salesman):**
```python
[('user_id', '=', user.id)]
```

Since group rules combine with OR, a manager (who is in both groups) satisfies Rule 1 and sees everything.

## 5. Department-Based Access

**Use case:** Users can only see records belonging to their department.
```python
[('department_id', '=', user.employee_id.department_id.id)]
```

**Variant — include child departments:**
```python
[('department_id', 'child_of', user.employee_id.department_id.id)]
```

## 6. Partner-Based Portal Access

**Use case:** Portal users can only see records linked to their own contact/company.
```python
[('partner_id', '=', user.partner_id.id)]
```

**Variant — include records linked to the portal user's parent company:**
```python
['|',
    ('partner_id', '=', user.partner_id.id),
    ('partner_id', '=', user.partner_id.commercial_partner_id.id)
]
```

## 7. Date-Range Visibility (Current Year)

**Use case:** Users can only see records from the current calendar year.
```python
[('date', '>=', time.strftime('%Y-01-01'))]
```

**Variant — last 6 months:**
```python
[('date', '>=', (datetime.datetime.now() - datetime.timedelta(days=180)).strftime('%Y-%m-%d'))]
```

## 8. Stage-Based Access

**Use case:** Regular users cannot see cancelled or archived records.
```python
[('state', 'not in', ['cancel'])]
```

**Variant — only see active, non-draft records:**
```python
[('state', 'in', ['confirmed', 'done']), ('active', '=', True)]
```

## 9. Country or Region-Based Access

**Use case:** Users see records where the partner's country matches their own company's country.
```python
[('partner_id.country_id', '=', user.company_id.country_id.id)]
```

## Tips for Record Rules

- **Test as the target user**: Admin bypasses most record rules. Log in as a non-admin user to verify.
- **Global rules** (no group set): ALL must be satisfied (AND logic).
- **Group rules**: at least ONE rule for any of the user's groups must be satisfied (OR within groups, AND across different security categories).
- **Domain fields must be stored**: using non-stored computed fields in record rule domains causes errors.
- **Available variables**: `user` (current user), `company_ids` (user's companies), `company_id` (active company), `time`, `datetime`.
- **Performance**: complex domains with deep relational traversal (e.g., `partner_id.parent_id.user_id`) can slow down queries. Keep domains as simple as possible.
- **Debugging**: enable developer mode > check Settings > Technical > Security > Record Rules for active rules on the model. Use the "Test" button if available.
