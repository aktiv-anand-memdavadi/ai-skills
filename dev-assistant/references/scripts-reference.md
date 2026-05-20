# Scripts Reference

**ALWAYS use these scripts for Odoo queries. NEVER make direct API calls.**

Scripts include: `department_id=4` filter, `es_ES` context, CTO exclusions, automatic pagination.

## Base Scripts

### odoo_call.sh
Generic call. Auto-detects JSON-RPC (<19.0) or JSON2 (>=19.0).
```bash
./scripts/odoo_call.sh <model> <method> <domain> <fields> [kwargs]
```

### odoo_search_all.sh
Paginated search (ALL records, 100 at a time).
```bash
./scripts/odoo_search_all.sh <model> <domain> <fields> [order]
```

### calculate_hours.py
**ALWAYS use for calculations. NEVER calculate manually.**
```bash
./scripts/get_timesheets.sh 175 2026-01-01 2026-01-31 2>/dev/null | python3 scripts/calculate_hours.py
```
Output: JSON with total, billable, unbillable, bonus, pct_billable, validation, HH:MM format.

## Employee & Timesheets

| Script | Usage | Example |
|---|---|---|
| `get_employee.sh` | Search by name/email | `./scripts/get_employee.sh "David"` |
| `get_timesheets.sh` | Employee timesheets | `./scripts/get_timesheets.sh 175 2026-01-01 2026-01-31` |
| `get_leaves.sh` | Validated absences | `./scripts/get_leaves.sh 175 2026-01-01 2026-01-31` |
| `get_project_allocations.sh` | Allocated hours | `./scripts/get_project_allocations.sh "[925,997]"` |

## Team Scripts

| Script | Usage | Example |
|---|---|---|
| `get_teams.sh` | Search team by name | `./scripts/get_teams.sh Tokyo` → id=28 |
| `get_team_employees.sh` | Team employees | `./scripts/get_team_employees.sh 28` |
| `get_team_timesheets.sh` | Team timesheets | `./scripts/get_team_timesheets.sh 33 2026-01-27 2026-02-02` |
| `get_team_leaves.sh` | Team vacations | `./scripts/get_team_leaves.sh 33 2026-02-01 2026-03-01` |
| `get_team_projects.sh` | Team projects | `./scripts/get_team_projects.sh 28` |
| `get_team_pending_slots.sh` | NOT completed slots | `./scripts/get_team_pending_slots.sh 33 2026-01-27` |

**Known teams:** Tokyo(28), Roma(29), Paris(30), Programación(31), Servicios(32), Mónaco(33)

**If user gives a name, search for ID first:** `get_teams.sh Tokyo` → id=28 → `get_team_employees.sh 28`

## Planning & Projects

| Script | Usage | Example |
|---|---|---|
| `get_planning_slots.sh` | Employee planning | `./scripts/get_planning_slots.sh 175 2026-01-27 [true]` |
| `get_employee_project_planning.sh` | Employee-project hour planning | `./scripts/get_employee_project_planning.sh "[51,183]" "[100]" 2026-02-05 2026-03-07` |
| `get_upcoming_releases.sh` | Production releases | `./scripts/get_upcoming_releases.sh 28 2026-02-05 2026-03-07` |
| `get_project_timesheets.sh` | Project timesheets | `./scripts/get_project_timesheets.sh 997 2026-01-01 2026-01-31` |
| `get_task_details.sh` | Task details | `./scripts/get_task_details.sh 1234 [true]` |
