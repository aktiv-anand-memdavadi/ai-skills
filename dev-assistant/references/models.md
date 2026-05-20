# Odoo Models - Complete Reference

Detailed documentation of all Odoo models and fields used in the dev-assistant skill.

---

## Model Index

| Model | Description | Main script |
|-------|-------------|-------------|
| [hr.employee](#hremployee) | Employees | `get_employee.sh`, `get_team_employees.sh` |
| [crm.team](#crmteam) | Work teams | `get_teams.sh` |
| [account.analytic.line](#accountanalyticline) | Timesheets | `get_timesheets.sh`, `get_project_timesheets.sh` |
| [project.project](#projectproject) | Projects | `odoo_call.sh` |
| [project.project.hour.line](#projectprojecthourline) | Hour allocation | `get_project_allocations.sh` |
| [project.task](#projecttask) | Tasks | `get_task_details.sh` |
| [hr.leave](#hrleave) | Leaves/Vacations | `get_leaves.sh` |
| [planning.slot](#planningslot) | Weekly planning | `get_planning_slots.sh` |
| [mail.message](#mailmessage) | Chatter messages | `get_task_details.sh` |

---

## hr.employee

**Description**: Company employees. Central model for identifying who logs hours.

**Script**: `get_employee.sh`, `get_team_employees.sh`

### Fields

| Field | Type | Description | When to use |
|-------|------|-------------|-------------|
| `id` | Integer | Unique employee ID | Always. It's the key for relating to other models |
| `name` | Char | Full name | For displaying in reports |
| `department_id` | Many2one → `hr.department` | Department the employee belongs to | **CRITICAL**: Filter by `department_id = 4` for Development only |
| `x_studio_team_id` | Many2one → `crm.team` | Work team (Tokyo, Monaco, etc.) | For team reports. Use ID, not name |
| `effective_hours_pct` | Float (0-1) | Employee's billable hours target | For calculating status (✅🟡🔴) by comparing with actual % |
| `work_email` | Char | Corporate email | For finding employee by email |
| `active` | Boolean | Whether the employee is active | Always filter `active = true` |
| `resource_calendar_id` | Many2one | Work calendar | For calculating expected working hours |

### Mandatory filters

```python
# Only active Development employees
[["department_id", "=", 4], ["active", "=", true]]

# Exclude CTOs
[["id", "not in", [194, 193]]]

# Only employees with billability target
[["effective_hours_pct", ">", 0]]
```

### Relations

```
hr.employee
    ├── department_id → hr.department (Development = 4)
    ├── x_studio_team_id → crm.team (Tokyo = 28, Monaco = 33, etc.)
    └── resource_calendar_id → resource.calendar
```

---

## crm.team

**Description**: Work teams. Employees belong to a team via `x_studio_team_id`.

**Script**: `get_teams.sh`

### Fields

| Field | Type | Description | When to use |
|-------|------|-------------|-------------|
| `id` | Integer | Unique team ID | For filtering employees by team |
| `name` | Char | Team name | For displaying in reports and searching by name |
| `active` | Boolean | Whether the team is active | Filter active teams |

### Known teams

| ID | Name | Description |
|----|------|-------------|
| 1 | Indaws | General team |
| 24 | Marketing | Marketing (NOT Development) |
| 28 | Tokyo | Development team |
| 29 | Roma | Development team |
| 30 | Paris | Development team |
| 31 | Programación | Development team |
| 32 | Servicios | Services/support team |
| 33 | Mónaco | Development team |

### Typical usage

```bash
# User says: "Tokyo report"
# Step 1: Find team ID
./scripts/get_teams.sh Tokyo  # → [{"id": 28, "name": "Tokyo"}]

# Step 2: Use ID to get employees
./scripts/get_team_employees.sh 28
```

---

## account.analytic.line

**Description**: Timesheets. Each record is an hour entry by an employee for a project/task.

**Script**: `get_timesheets.sh`, `get_project_timesheets.sh`

### Fields

| Field | Type | Description | When to use |
|-------|------|-------------|-------------|
| `id` | Integer | Unique entry ID | Identifier |
| `date` | Date | Entry date | Filter by period (date >= X AND date <= Y) |
| `employee_id` | Many2one → `hr.employee` | Employee who logged | For grouping by employee or filtering by Development |
| `project_id` | Many2one → `project.project` | Project | For grouping by project |
| `task_id` | Many2one → `project.task` | Task (can be `false`) | For task-level breakdown. If `false` → "No task assigned" |
| `unit_amount` | Float | Total hours logged | Sum for total hours |
| `billable_unit_amount` | Float | Billable hours | For calculating billable % |
| `unbillable_unit_amount` | Float | Non-billable hours | For detecting overruns and alarms |
| `x_studio_bonus_unit_amount` | Float | On-time hours (for bonus) | Billable hours logged on time. If logged late → 0.7x penalty |
| `name` | Char | Work description | For non-billable hours detail |
| `holiday_id` | Many2one | Related leave | **Exclude if != false** (automatic vacation entries) |
| `global_leave_id` | Many2one | Related public holiday | **Exclude if != false** (automatic holiday entries) |

### Mandatory filters

```python
# Exclude automatic vacation/holiday entries
[["holiday_id", "=", false], ["global_leave_id", "=", false]]

# Filter by period
[["date", ">=", "2026-01-01"], ["date", "<=", "2026-01-31"]]

# Filter by employee
[["employee_id", "=", EMPLOYEE_ID]]

# Filter by project
[["project_id", "=", PROJECT_ID]]
```

### Common calculations

```python
# Billable percentage
billable_pct = (sum(billable_unit_amount) / sum(unit_amount)) * 100

# On-time hours percentage (for bonus)
# x_studio_bonus_unit_amount = billable hours logged within the deadline
on_time_pct = (sum(x_studio_bonus_unit_amount) / sum(billable_unit_amount)) * 100

# Status vs individual target
target = hr.employee.effective_hours_pct * 100
if billable_pct >= target:
    status = "✅ OK"
elif billable_pct >= target - 10:
    status = "🟡 WARNING"
else:
    status = "🔴 CRITICAL"
```

### On-time hours (bonus)

On-time hours (`x_studio_bonus_unit_amount`) are billable hours that were logged within the established deadline. If a timesheet entry is logged late, Odoo applies a 0.7x penalty to those hours for the bonus calculation.

**Display format:**
- In table: separate "On time" column with HH:MM format
- In detail: inline with italics: `HH:MM bill. *(HH:MM on time)*`

---

## project.project

**Description**: Projects. Contains basic project information.

**Script**: `odoo_call.sh` (direct call)

### Fields

| Field | Type | Description | When to use |
|-------|------|-------------|-------------|
| `id` | Integer | Unique project ID | Identifier. Format in reports: `#ID - Name` |
| `name` | Char | Project name | For displaying in reports |
| `partner_id` | Many2one → `res.partner` | Client | For showing client in project report |
| `date_start` | Date | Start date | Project information |
| `date` | Date | Expected end date | Project information |
| `stage_id` | Many2one → `project.project.stage` | Stage (Done, In Progress, etc.) | For detecting closed projects with new hours |
| `x_studio_crm_team_id` | Many2one → `crm.team` | Project's owning team | **Key**: For filtering projects by team (Tokyo=28, Monaco=33, etc.) |
| `x_studio_fecha_prevista_salida_produccin` | Date | Expected production release date | **Key for planning report**: Detect projects nearing production release |

### Field x_studio_crm_team_id

This field indicates which team the project belongs to. Used for:
- Filtering projects by team in planning reports
- Ensuring only the correct team's releases are shown
- Filtering hour planning (`project.project.plan.hour.line`) by team projects

```python
# Tokyo team projects (id=28)
[["x_studio_crm_team_id", "=", 28], ["active", "=", true]]
```

**Script**: `get_team_projects.sh`

### Field x_studio_fecha_prevista_salida_produccin

This field indicates the planned date for putting the project into production. Used in the planning preparation report to:
- List projects with production release in the next 30 days
- Detect conflicts with team vacations
- Alert of risks when there are vacations near the release date

```python
# Projects with production release in the next 30 days (for a specific team)
[
    ["x_studio_crm_team_id", "=", TEAM_ID],
    ["x_studio_fecha_prevista_salida_produccin", ">=", "TODAY"],
    ["x_studio_fecha_prevista_salida_produccin", "<=", "TODAY+30"],
    ["active", "=", true]
]
```

### Projects to exclude from reports

| ID | Name | Reason |
|----|------|--------|
| 1 | Interno | Internal project, shown separately |
| 100 | INDAWS | Internal project |
| 279 | INDAWS FORMACIONES | Internal project |

---

## project.project.hour.line

**Description**: Hour allocation by project and department. Defines how many hours each department has allocated for a project.

**Script**: `get_project_allocations.sh`

### Fields

| Field | Type | Description | When to use |
|-------|------|-------------|-------------|
| `id` | Integer | Unique ID | Identifier |
| `project_id` | Many2one → `project.project` | Project | For filtering by project |
| `department_id` | Many2one → `hr.department` | Department | **Priority**: Look for `department_id = 4` (Development), if not found use `department_id = false` (global) |
| `hours` | Float | Allocated hours | Total budgeted hours for the department |
| `total_billable_hours` | Float | Billable hours consumed | Historical cumulative |
| `total_unbillable_hours` | Float | Non-billable hours consumed | **Historical overrun**. If > 0, the project is in the red |
| `total_hours_available` | Float | Available hours | If <= 0, project exhausted |

### Line selection logic

```python
# For a project, look for allocation:
# 1. First look for Development line
line = search([["project_id", "=", PROJECT_ID], ["department_id", "=", 4]])

# 2. If not found, look for global line
if not line:
    line = search([["project_id", "=", PROJECT_ID], ["department_id", "=", false]])

# 3. If neither exists → "No allocation" 🔴
```

### Project status calculation

```python
if not line:
    status = "🔴 No allocation"
else:
    overrun_pct = (total_unbillable_hours / hours) * 100
    if overrun_pct > 30:
        status = f"🔴 -{overrun_pct:.0f}%"
    elif overrun_pct > 0:
        status = f"🟡 -{overrun_pct:.0f}%"
    else:
        status = "✅ OK"
```

---

## project.project.plan.hour.line

**Description**: Hour planning by employee and project. Defines how many hours each employee has planned for a project in a specific period. Used for detecting conflicts between vacations and deliveries.

**Script**: `get_employee_project_planning.sh`

### Fields

| Field | Type | Description | When to use |
|-------|------|-------------|-------------|
| `id` | Integer | Unique ID | Identifier |
| `plan_id` | Many2one → `project.project.plan.hour` | Parent plan | Relation to the general plan |
| `project_id` | Many2one → `project.project` | Project | For filtering by project |
| `employee_id` | Many2one → `hr.employee` | Assigned employee | **Key**: For detecting conflicts with vacations. If `false`, the planning is for the entire department |
| `department_id` | Many2one → `hr.department` | Department | Filter by `department_id = 4` (Development) |
| `date_start` | Date | Period start date | For filtering active planning |
| `date_end` | Date | Period end date | For detecting overlap with vacations |
| `hours` | Float | Planned hours | Total hours assigned to the employee for this project in the period |
| `hours_spent` | Float | Hours consumed (computed) | Hours already logged in the period |
| `remaining_hours` | Float | Remaining hours (computed) | `hours - hours_spent`. If > 0, there is pending work |
| `name` | Char | Description | Additional information |

### Usage for vacation-production conflict detection

```python
# Find planning for an employee that overlaps with their vacations
# Example: Employee 183 has vacations from 11/02 to 13/02

affected_planning = search([
    ["employee_id", "=", 183],
    ["date_start", "<=", "2026-02-13"],  # Vacation end
    ["date_end", ">=", "2026-02-11"],    # Vacation start
    ["remaining_hours", ">", 0]          # With pending work
])

# For each planning, check if the project has an upcoming production release
for plan in affected_planning:
    project = plan.project_id
    if project.x_studio_fecha_prevista_salida_produccin:
        release_date = project.x_studio_fecha_prevista_salida_produccin
        # If release is within 7 days after vacation → ALERT
```

### Risk states for vacations

| Condition | Status |
|-----------|--------|
| Vacation within 3 days before production release | 🔴 **Critical** |
| Vacation within 7 days before production release | 🟡 **At risk** |
| No conflict | ✅ **OK** |

### Relations

```
project.project.plan.hour.line
    ├── project_id ────────→ project.project
    │                              └── x_studio_fecha_prevista_salida_produccin (release date)
    ├── employee_id ───────→ hr.employee
    │                              └──← hr.leave (vacations)
    └── department_id ─────→ hr.department
```

---

## project.task

**Description**: Project tasks. Contains planning and execution information.

**Script**: `get_task_details.sh`

### Fields

| Field | Type | Description | When to use |
|-------|------|-------------|-------------|
| `id` | Integer | Unique ID | Identifier. Format: `#ID - Name` |
| `name` | Char | Task name | For displaying in reports |
| `project_id` | Many2one → `project.project` | Parent project | For grouping tasks by project |
| `stage_id` | Many2one → `project.task.type` | Current stage | For showing task status |
| `priority` | Selection (0/1) | Priority | 0 = Normal, 1 = High |
| `date_deadline` | Date | Deadline | For showing in task info |
| `planned_hours` | Float | Planned/estimated hours | For calculating deviation |
| `effective_hours` | Float | Actual hours (computed) | Total hours logged on the task |
| `remaining_hours` | Float | Remaining hours | `planned_hours - effective_hours`. If < 0, exceeded |
| `description` | Html | Detailed description | For showing context. Clean HTML |
| `user_ids` | Many2many → `res.users` | Assigned users | For showing assignees |
| `x_studio_review_user_id` | Many2one → `res.users` | User who reviews/assigns | Contact if information is missing |

### Deviation calculation

```python
deviation = effective_hours - planned_hours

if planned_hours == 0:
    status = "⚠️ Not estimated"
elif deviation / planned_hours > 0.30:
    status = f"🔴 +{(deviation/planned_hours)*100:.0f}%"
elif deviation / planned_hours > 0:
    status = f"🟡 +{(deviation/planned_hours)*100:.0f}%"
else:
    status = "✅ OK"
```

---

## hr.leave

**Description**: Employee absences and vacations.

**Script**: `get_leaves.sh`

### Fields

| Field | Type | Description | When to use |
|-------|------|-------------|-------------|
| `id` | Integer | Unique ID | Identifier |
| `employee_id` | Many2one → `hr.employee` | Employee | For filtering absences for an employee |
| `date_from` | Datetime | Absence start | For calculating days in the period |
| `date_to` | Datetime | Absence end | For calculating days in the period |
| `number_of_days` | Float | Absence days | For subtracting from working days |
| `holiday_status_id` | Many2one → `hr.leave.type` | Absence type | Vacation, sick leave, etc. |
| `state` | Selection | Status | **Only use `state = 'validate'`** (approved) |

### Working hours calculation

```python
# Working days in the period (Mon-Fri)
working_days = count_working_days(start_date, end_date)

# Subtract approved absences
absence_hours = sum(number_of_days) * 8  # 8h per day

# Expected working hours
working_hours = (working_days * 8) - absence_hours
```

---

## planning.slot

**Description**: Weekly planning slots. Defines what tasks an employee has assigned and whether they've been completed.

**Scripts**: `get_planning_slots.sh`, `get_team_pending_slots.sh`

### Fields

| Field | Type | Description | When to use |
|-------|------|-------------|-------------|
| `id` | Integer | Unique ID | Identifier |
| `name` | Char | Slot name/description | For showing additional information |
| `employee_id` | Many2one → `hr.employee` | Assigned employee | For filtering by employee |
| `start_datetime` | Datetime | Slot start | For filtering by week and showing when |
| `end_datetime` | Datetime | Slot end | For calculating duration |
| `allocated_hours` | Float | Planned hours | Hours assigned to complete the task |
| `project_id` | Many2one → `project.project` | Project | For context and grouping |
| `x_studio_done` | Boolean | Whether it's completed | **Key for report**: `false` = pending task |
| `state` | Selection | Slot state | `draft`, `published`, `done` |
| `role_id` | Many2one → `planning.role` | Employee role | Optional, for filtering by work type |
| `company_id` | Many2one → `res.company` | Company | Multi-company |

### Useful computed/related fields

| Field | Type | Description |
|-------|------|-------------|
| `allocated_percentage` | Float | Assigned time percentage |
| `working_days_count` | Integer | Slot working days |

### Slot states (state)

| Value | Description |
|-------|-------------|
| `draft` | Draft (not published) |
| `published` | Published (visible to employee) |
| `done` | Marked as completed by the system |

### Field x_studio_done

**IMPORTANT**: This field indicates whether the employee has marked the task as completed in the planning.

- `x_studio_done = false` → Task NOT completed (pending)
- `x_studio_done = true` → Task completed

**Usage in weekly preparation report:**
```python
# Tasks planned for the previous week NOT completed
[
    ["employee_id", "in", [TEAM_EMPLOYEE_IDS]],
    ["start_datetime", ">=", "PREVIOUS_WEEK_MONDAY"],
    ["start_datetime", "<", "THIS_WEEK_MONDAY"],
    ["x_studio_done", "=", false]
]
```

### Common filters

```python
# Slots for an employee in a week
[
    ["employee_id", "=", EMPLOYEE_ID],
    ["start_datetime", ">=", "2026-01-27"],  # Monday
    ["start_datetime", "<", "2026-02-03"]    # Next Monday
]

# Pending (not completed) slots for a team
[
    ["employee_id", "in", [EMPLOYEE_IDS]],
    ["start_datetime", ">=", "2026-01-27"],
    ["start_datetime", "<", "2026-02-03"],
    ["x_studio_done", "=", false]
]

# Only published slots
[["state", "=", "published"]]
```

### Relations

```
planning.slot
    ├── employee_id ────────→ hr.employee
    └── project_id ─────────→ project.project
```

---

## mail.message

**Description**: Chatter messages for any model. Used to get task comments.

**Script**: `get_task_details.sh` (with `include_chatter = true`)

### Fields

| Field | Type | Description | When to use |
|-------|------|-------------|-------------|
| `id` | Integer | Unique ID | Identifier |
| `model` | Char | Related model | Filter by `model = 'project.task'` |
| `res_id` | Integer | Record ID | Filter by `res_id = TASK_ID` |
| `body` | Html | Message content | Clean HTML for display |
| `author_id` | Many2one → `res.partner` | Author | For showing who wrote it |
| `date` | Datetime | Message date | For chronological sorting |
| `message_type` | Selection | Message type | **Only include**: `comment`, `email`. **Exclude**: automatic notifications |

### Filters for useful chatter

```python
# Only comments and emails, not automatic notifications
[
    ["model", "=", "project.task"],
    ["res_id", "=", TASK_ID],
    ["message_type", "in", ["comment", "email"]]
]
```

---

## Model Relations

```
hr.employee
    │
    ├── x_studio_team_id ──────────────────→ crm.team
    │
    ├── department_id ─────────────────────→ hr.department (Development = 4)
    │
    └──← employee_id ──────────────────────── account.analytic.line (timesheets)
                                                    │
                                                    ├── project_id ────→ project.project
                                                    │                         │
                                                    │                         └──← project_id ── project.project.hour.line
                                                    │
                                                    └── task_id ───────→ project.task
                                                                              │
                                                                              └──← res_id ────── mail.message
```

---

## Hour Format

**MANDATORY**: Always display hours in **HH:MM** format, never in decimals.

```python
def format_hours(decimal):
    hours = int(decimal)
    minutes = round((decimal - hours) * 60)
    return f"{hours:02d}:{minutes:02d}"

# Examples:
# 2.5    → 02:30
# 8.75   → 08:45
# 125.25 → 125:15
```

---

## Scripts and Models Summary

| Script | Models queried |
|--------|---------------|
| `get_employee.sh` | `hr.employee` |
| `get_teams.sh` | `crm.team` |
| `get_team_employees.sh` | `hr.employee` (filtered by `crm.team`) |
| `get_team_projects.sh` | `project.project` (filtered by `x_studio_crm_team_id`) |
| `get_timesheets.sh` | `account.analytic.line` |
| `get_team_timesheets.sh` | `account.analytic.line` (filtered by team) |
| `get_project_timesheets.sh` | `account.analytic.line` |
| `get_leaves.sh` | `hr.leave` |
| `get_team_leaves.sh` | `hr.leave` (filtered by team) |
| `get_project_allocations.sh` | `project.project.hour.line` |
| `get_task_details.sh` | `project.task`, `mail.message` |
| `get_planning_slots.sh` | `planning.slot` |
| `get_team_pending_slots.sh` | `planning.slot` (filtered by team, x_studio_done=false) |
| `get_employee_project_planning.sh` | `project.project.plan.hour.line` |
| `get_upcoming_releases.sh` | `project.project` (filtered by release date and team) |
