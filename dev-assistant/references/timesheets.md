# Timesheets

Technical documentation for timesheet queries (individual and team).

## Odoo Models

### account.analytic.line (Timesheets)

| Field | Type | Description |
|-------|------|-------------|
| `date` | Date | Entry date |
| `employee_id` | Many2one | Employee |
| `project_id` | Many2one | Project |
| `task_id` | Many2one | Task |
| `unit_amount` | Float | Hours logged (decimal) |
| `name` | Char | Work description |
| `billable_unit_amount` | Float | Billable hours |
| `unbillable_unit_amount` | Float | Non-billable hours |
| `x_studio_bonus_unit_amount` | Float | On-time hours (for bonus). Billable hours logged on time. If logged late, 0.7x penalty applies |

### project.project.hour.line (Hour allocation)

| Field | Type | Description |
|-------|------|-------------|
| `project_id` | Many2one | Project |
| `department_id` | Many2one | Department (Development = 4, false = global) |
| `hours` | Float | Allocated hours |
| `total_billable_hours` | Float | Billable hours consumed |
| `total_unbillable_hours` | Float | Non-billable hours consumed (historical overrun) |
| `total_hours_available` | Float | Available hours (if <= 0, project exhausted) |

### hr.employee (Employee)

| Field | Type | Description |
|-------|------|-------------|
| `id` | Integer | Employee ID |
| `name` | Char | Name |
| `department_id` | Many2one | Department |
| `x_studio_team_id` | Many2one → `crm.team` | Team |
| `effective_hours_pct` | Float | Billable hours target (0-1) |
| `resource_calendar_id` | Many2one | Work calendar |

### crm.team (Teams)

The field `hr.employee.x_studio_team_id` is a Many2one to `crm.team`.

| Field | Type | Description |
|-------|------|-------------|
| `id` | Integer | Team ID |
| `name` | Char | Team name |
| `active` | Boolean | Whether active |

**Known teams:**

| ID | Name |
|----|------|
| 1 | Indaws |
| 24 | Marketing |
| 28 | Tokyo |
| 29 | Roma |
| 30 | Paris |
| 31 | Programación |
| 32 | Servicios |
| 33 | Mónaco |

**Search team by name:**
```bash
./scripts/get_teams.sh Tokyo    # Returns [{"id": 28, "name": "Tokyo"}]
./scripts/get_teams.sh          # Lists all teams
```

### hr.leave (Absences)

| Field | Type | Description |
|-------|------|-------------|
| `employee_id` | Many2one | Employee |
| `date_from` | Datetime | Absence start |
| `date_to` | Datetime | Absence end |
| `number_of_days` | Float | Absence days |
| `holiday_status_id` | Many2one | Absence type |
| `state` | Selection | Status ('validate' = approved) |

## Calculations

### ⛔ CALCULATION RULES - NEVER ESTIMATE

**CRITICAL: Calculation errors are UNACCEPTABLE.**

```
Total hours     = sum(unit_amount)                  from all records
Billable hours  = sum(billable_unit_amount)         from all records
Non-bill. hours = sum(unbillable_unit_amount)       from all records
On-time hours   = sum(x_studio_bonus_unit_amount)   from all records
```

**On-time hours (bonus):**
- These are billable hours logged within the deadline
- If the entry is logged late, a 0.7x penalty applies
- Used to calculate the employee's quarterly bonus
- `% on time = (on_time_hours / billable_hours) × 100`

**Rules:**
1. NEVER estimate visually - ALWAYS sum the JSON fields
2. NEVER round arbitrarily
3. NEVER invent data

**Mandatory validation:**
```
billable + unbillable ≈ total (tolerance ±0.5h)
```

If it doesn't match, THERE IS AN ERROR. Review calculations.

**Recommended script:**
```bash
./scripts/get_timesheets.sh <emp_id> <from> <to> 2>/dev/null | python3 scripts/calculate_hours.py
```

### Hour Format

**MANDATORY**: Always display hours in **HH:MM** format, never in decimals.

```
hours = integer part
minutes = (decimal part * 60) rounded
Example: 2.75h → 02:45
```

### Work Week

- **Start**: Monday
- **End**: Sunday
- **Working days**: Monday to Friday (5 days)
- **Standard hours**: 08:00 per working day

```
TODAY = current date
DAY_OF_WEEK = day of the week (1=Monday, 7=Sunday)
MONDAY = TODAY - (DAY_OF_WEEK - 1) days
SUNDAY = MONDAY + 6 days
```

### Current Periods

If the requested period includes TODAY:
- **END_DATE = TODAY**, not the theoretical end of the period
- Working days = only Mon-Fri from START_DATE to TODAY
- Expected hours = working days × 8

### Working Hours

```
working_days = days from Monday to today (only Mon-Fri)
absence_hours = sum(number_of_days) * 8 from validated absences
working_hours = (working_days * 8) - absence_hours
```

### Logging Balance

```
logged_hours = sum(unit_amount) from entries up to today
balance = logged_hours - working_hours
If balance < 0 → missing hours to log
If balance > 0 → ahead (extra work, weekend)
```

### Billable Hours Percentages

```
total_billable = sum(billable_unit_amount)
total_non_billable = sum(unbillable_unit_amount)
pct_billable = (total_billable / total_logged) * 100
```

## Alarm Indicators

| Icon | Level | When to use |
|------|-------|-------------|
| 🔴 | **CRITICAL** | Missing hours, project 100% non-billable, very negative balance |
| 🟡 | **WARNING** | Internal project, non-billable % > 15%, day with < 6h |
| ✅ | **OK** | No issues, positive balance |

### Alarm Criteria (vs Individual Target)

The billable hours target is **individual per employee** (`effective_hours_pct` from `hr.employee`, value 0-1).

| % Billable vs Target | Status |
|----------------------|--------|
| >= target | ✅ OK |
| target - 10% to target | 🟡 WARNING |
| < target - 10% | 🔴 CRITICAL |

**Example**: If `effective_hours_pct = 0.75` (target 75%):
- >= 75% = ✅ OK
- 65-74% = 🟡 WARNING
- < 65% = 🔴 CRITICAL

**Example**: If `effective_hours_pct = 0.60` (target 60%):
- >= 60% = ✅ OK
- 50-59% = 🟡 WARNING
- < 50% = 🔴 CRITICAL

**Internal > 25%**: Marked with additional warning, but does NOT change the overall status.

## Allocation Line Selection

To determine the allocated hours for a project:

1. Look for lines in `project.project.hour.line` with `department_id = 4` (Development)
2. If not found, look for lines with `department_id = false` (global)
3. Filter by date: `date_from <= period_end_date` AND (`date_to >= period_start_date` OR `date_to = false`)

**Possible cases:**
1. **Project with `total_hours_available = 0`**: Hours exhausted
2. **Project NOT found**: No hours allocated (consulting error)
3. **Project with `total_hours_available > 0`**: Still has margin

---

## Individual Report

**Script**: `scripts/get_timesheets.sh`
**Template**: `templates/timesheet-individual.md`

### Required queries

1. **Employee** (scripts/get_employee.sh)
2. **Timesheets** (scripts/get_timesheets.sh)
3. **Absences** (scripts/get_leaves.sh)
4. **Project allocations** (scripts/get_project_allocations.sh)

### Timesheet exclusions

Exclude records with:
- `holiday_id != false` (automatic vacation entries)
- `global_leave_id != false` (automatic holiday entries)

---

## Team/Department Report

**Script**: `scripts/get_team_employees.sh`
**Template**: `templates/timesheet-team.md`

### ⚠️ CRITICAL RESTRICTION

**ONLY employees from the Development department (`department_id = 4`).**

NEVER include employees from other departments in team reports, even if they belong to the same team in Odoo.

### Report Types

| Type | Description | Who requests it |
|------|-------------|-----------------|
| **By team** | Development employees from a specific team | Team Leader / CTO |
| **Full department** | All Development employees | CTO |

### Mandatory filters

**Always apply:**
- `[["department_id", "=", 4]]` (ONLY Development)
- `[["x_studio_team_id", "in", [TEAM_IDS]]]` (requested teams)
- `[["active", "=", true]]`
- `[["effective_hours_pct", ">", 0]]`

### ⚠️ MANDATORY SCRIPT USAGE

**ALWAYS use scripts from `./scripts/` to get data. NEVER make direct API calls.**

| Script | Usage |
|--------|-------|
| `scripts/get_team_employees.sh 33` | Employees of one team |
| `scripts/get_team_employees.sh "[33,34]"` | Employees of multiple teams |
| `scripts/get_team_employees.sh` | All Development employees |
| `scripts/get_timesheets.sh <emp_id> <from> <to>` | Timesheets |
| `scripts/get_leaves.sh <emp_id> <from> <to>` | Absences |
| `scripts/get_project_allocations.sh "[ids]"` | Project allocations |

### Employee Exclusions

Always exclude:
- CTOs: David Gómez Quilón (id=194), Jesús Vargas Sánchez (id=193)
- Employees with `effective_hours_pct = 0`
- Employees from other departments (NOT Development)

### Status Criteria per Employee

Compare **actual billable %** vs **individual target** (`effective_hours_pct`):

| % Billable vs Target | Status |
|----------------------|--------|
| >= target | ✅ OK |
| target - 10% to target | 🟡 WARNING |
| < target - 10% | 🔴 CRITICAL |

**Example**: If target = 75%:
- >= 75% = ✅ OK
- 65-74% = 🟡 WARNING
- < 65% = 🔴 CRITICAL

### Projects with Non-Billable Hours Table

**IMPORTANT**: Show ALL projects where Development employees have logged NON-BILLABLE hours in the period.

**⚠️ ONLY count hours from employees in the Development department (`department_id = 4`).**

**Generation process:**

1. Get list of employees belonging to Development (`department_id = 4`)
2. Get timesheets ONLY from those employees in the period
3. Group by project and sum `unbillable_unit_amount`
4. Filter projects with non-billable hours > 0
5. For each project, look for its allocation line in `project.project.hour.line`:
   - First look for `department_id = 4` (Development)
   - If not found, use line with `department_id = false` (global)
   - If neither exists → "No allocation"
6. Calculate status based on % historical overrun:
   - No allocation → 🔴
   - Overrun > 30% → 🔴
   - Overrun 1-30% → 🟡
   - Overrun <= 0% → ✅
7. **Order**: "No allocation" first, then by % overrun descending
8. **Exclude**: Internal Project (id=1), INDAWS (id=100), INDAWS FORMACIONES (id=279)

### Full Department Report

Group employees by team with subtotals per team.

---

## Notes

- Consulting allocates hours by department, but doesn't always update
- Development usually needs more hours than allocated
- `total_hours_available <= 0` indicates project with no margin
- Weekends: if hours are logged, show as extra work
- Holidays: verify in hr.leave or company calendar
- "Internal" project: 🟡 if <= 25% of total, 🔴 if > 25%
