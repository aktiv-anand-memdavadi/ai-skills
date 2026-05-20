# Project Hours Report

Technical documentation for the project hours and task breakdown report.

## ⚠️ CRITICAL RESTRICTION: DEVELOPMENT ONLY

**This report shows EXCLUSIVELY hours from employees in the Development department (`department_id = 4`).**

Even though other departments (Consulting, Design, etc.) may have logged hours on the project, this report ONLY shows Development hours.

---

## Odoo Models

### project.project (Project)

| Field | Type | Description |
|-------|------|-------------|
| `id` | Integer | Project ID |
| `name` | Char | Project name |
| `partner_id` | Many2one | Client |
| `date_start` | Date | Start date |
| `date` | Date | Expected end date |
| `stage_id` | Many2one | Project stage |

### project.project.hour.line (Hour allocation)

| Field | Type | Description |
|-------|------|-------------|
| `project_id` | Many2one | Project |
| `department_id` | Many2one | Department (4 = Development, false = global) |
| `hours` | Float | Allocated hours |
| `total_billable_hours` | Float | Billable hours consumed |
| `total_unbillable_hours` | Float | Non-billable hours (historical overrun) |
| `total_hours_available` | Float | Available hours |

### account.analytic.line (Timesheets)

| Field | Type | Description |
|-------|------|-------------|
| `date` | Date | Entry date |
| `employee_id` | Many2one | Employee |
| `project_id` | Many2one | Project |
| `task_id` | Many2one | Task (can be false) |
| `unit_amount` | Float | Hours logged |
| `billable_unit_amount` | Float | Billable hours |
| `unbillable_unit_amount` | Float | Non-billable hours |
| `name` | Char | Work description |

### project.task (Task)

| Field | Type | Description |
|-------|------|-------------|
| `id` | Integer | Task ID |
| `name` | Char | Name |
| `project_id` | Many2one | Project |
| `planned_hours` | Float | Planned hours |
| `effective_hours` | Float | Actual hours (computed) |
| `remaining_hours` | Float | Remaining hours |
| `stage_id` | Many2one | Stage |

### hr.employee (Employee)

| Field | Type | Description |
|-------|------|-------------|
| `id` | Integer | Employee ID |
| `name` | Char | Name |
| `department_id` | Many2one | Department (4 = Development) |

---

## Required Queries

### 1. Project information

```bash
./scripts/odoo_call.sh "project.project" "search_read" \
  "[[\"id\", \"=\", PROJECT_ID]]" \
  "[\"id\", \"name\", \"partner_id\", \"date_start\", \"date\", \"stage_id\"]"
```

### 2. Hour allocation

```bash
./scripts/get_project_allocations.sh "[PROJECT_ID]"
```

### 3. Development employees

```bash
./scripts/get_team_employees.sh
```

Get list of IDs to filter timesheets.

### 4. Project timesheets

```bash
./scripts/get_project_timesheets.sh <project_id> <date_from> <date_to>
```

**Returns project timesheets for the period, WITHOUT filtering by department.**
The Development filter is applied afterwards by comparing `employee_id` with the list of Development employees.

### 5. Project tasks with planned hours

```bash
./scripts/odoo_call.sh "project.task" "search_read" \
  "[[\"project_id\", \"=\", PROJECT_ID]]" \
  "[\"id\", \"name\", \"planned_hours\", \"effective_hours\", \"stage_id\"]"
```

---

## ⚠️ MANDATORY SCRIPT USAGE

**ALWAYS use scripts from `./scripts/` to get data. NEVER make direct API calls.**

| Script | Usage |
|--------|-------|
| `scripts/get_project_timesheets.sh <id> <from> <to>` | Project timesheets |
| `scripts/get_project_allocations.sh "[id]"` | Hour allocation |
| `scripts/get_team_employees.sh` | Development employees |

---

## Filtering Process

### Filter timesheets by Development

1. Get list of Development employees with `get_team_employees.sh`
2. Extract array of IDs: `[emp1_id, emp2_id, ...]`
3. For each project timesheet, check if `employee_id[0]` is in the list
4. Only process timesheets that pass the filter

```
dev_employees = get_team_employees.sh → extract IDs
project_timesheets = get_project_timesheets.sh <id> <from> <to>

filtered_timesheets = []
for entry in project_timesheets:
    if entry.employee_id[0] in dev_employees:
        filtered_timesheets.append(entry)
```

---

## Calculations

### Hour Format

**MANDATORY**: Always display hours in **HH:MM** format, never in decimals.

```
hours = integer part
minutes = (decimal part * 60) rounded
Example: 2.75h → 02:45
```

### Totals by Developer

```
For each unique employee_id in filtered_timesheets:
    total = sum(unit_amount)
    billable = sum(billable_unit_amount)
    non_billable = sum(unbillable_unit_amount)
    billable_pct = (billable / total) * 100
```

### Totals by Task

```
For each unique task_id in filtered_timesheets:
    total = sum(unit_amount)
    billable = sum(billable_unit_amount)
    non_billable = sum(unbillable_unit_amount)
    planned = project.task.planned_hours
    deviation = total - planned
    deviation_pct = (deviation / planned) * 100 if planned > 0
```

### Project Status

```
allocation = get_project_allocations.sh "[id]"
if allocation is empty:
    status = "🔴 No allocation"
else:
    overrun_pct = (total_unbillable_hours / hours) * 100
    if overrun_pct > 30:
        status = "🔴 -XX%"
    elif overrun_pct > 0:
        status = "🟡 -XX%"
    else:
        status = "✅ OK"
```

---

## Alarm Indicators

### Project Status

| Condition | Status |
|-----------|--------|
| No hour allocation | 🔴 No allocation |
| Historical overrun > 30% | 🔴 **-XX%** |
| Historical overrun 1-30% | 🟡 **-XX%** |
| Historical overrun <= 0% | ✅ OK |

### Task Status

| Condition | Status |
|-----------|--------|
| No planned hours | ⚠️ Not estimated |
| Deviation > 30% | 🔴 **+XX%** |
| Deviation 1-30% | 🟡 **+XX%** |
| Deviation <= 0% | ✅ OK |

---

## Exclusions

### Automatic entries

Exclude records with:
- `holiday_id != false` (vacation entries)
- `global_leave_id != false` (holiday entries)

### Employees

Only include Development employees (`department_id = 4`).

---

## Notes

- The report always shows Development hours, even if the project has hours from other departments
- Tasks without `task_id` are grouped as "No task assigned"
- The historical overrun (`total_unbillable_hours`) is a computed field by Odoo, not recalculated
- If there is no hour allocation for Development, look for global allocation (`department_id = false`)
