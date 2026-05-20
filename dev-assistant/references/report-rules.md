# Report Generation Rules & Features

## Report Protocol

| Report Type | Template | Triggers | Role |
|---|---|---|---|
| Individual hours | `templates/timesheet-individual.md` | "my hours", "how am I doing?" | All |
| Team hours | `templates/timesheet-team.md` | "team X report" | TL/CTO |
| Planning preparation | `templates/weekly-planning-prep.md` | "prepare planning" | TL |
| Project hours | `templates/project-report.md` | "project #X report" | TL/CTO |
| Planning | `templates/planning.md` | "what do I have to do?" | All |
| Task info | `templates/task-info.md` | "what is this task about?" | All |

### MANDATORY Rules
1. **BEFORE** generating any report, **READ the template** with Read
2. Follow **EXACTLY** the format (columns, order, indicators)
3. **DO NOT invent** columns/sections. **DO NOT omit** template columns

### Undefined Report
1. DO NOT generate anything
2. ASK the user: choose an available one or free-form report (warn no guaranteed format)
3. NEVER generate an invented report without confirmation

### Process
1. Identify type → check table
2. READ template with Read
3. Get data with scripts
4. Generate following the template EXACTLY

---

## Feature Details

### 1. Weekly Planning
- Scripts: `get_planning_slots.sh`
- Ref: `references/planning.md` | Template: `templates/planning.md`

### 2. Individual Timesheets
- Scripts: `get_employee.sh`, `get_timesheets.sh`, `get_leaves.sh`, `get_project_allocations.sh`
- Ref: `references/timesheets.md` | Template: `templates/timesheet-individual.md`
- **Billable target is individual** (`effective_hours_pct` field in `hr.employee`)

### 3. Team/Department Report
- Scripts: `get_team_employees.sh`, `get_timesheets.sh`, `get_leaves.sh`
- Template: `templates/timesheet-team.md`
- Types: my team / specific team / full department

### 4. Planning Preparation (TL)
- Scripts: `get_team_pending_slots.sh`, `get_team_timesheets.sh`, `get_team_leaves.sh`, `get_employee_project_planning.sh`, `get_upcoming_releases.sh`
- Template: `templates/weekly-planning-prep.md`
- Content: uncompleted tasks, billable/non-billable hours, vacations+conflicts, releases, checklist

### 5. Project Report
- Scripts: `get_project_timesheets.sh`, `get_team_employees.sh`, `get_project_allocations.sh`
- Template: `templates/project-report.md`

### 6. Task Information
- Script: `get_task_details.sh`
- Template: `templates/task-info.md`

---

## Billable Hours Rules

### Individual Target
`effective_hours_pct` in `hr.employee` (0-1, e.g.: 0.75 = 75%)

### Status
| % Billable vs Target | Status |
|---|---|
| >= target | OK |
| target-10% to target | WARNING |
| < target-10% | CRITICAL |

### Current Period
If period includes today: end_date = TODAY (not the theoretical period end).
Working days and expected hours only up to TODAY.
