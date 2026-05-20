# Template: Project Hours Report

Output format for the hours and task breakdown of a specific project.

## ⚠️ CRITICAL RESTRICTION: DEVELOPMENT ONLY

**The entire report shows EXCLUSIVELY hours logged by employees from the Development department (`department_id = 4`).**

NEVER include hours from employees of other departments in this report.

---

## Header

```
📊 **Project #[ID] - [Project Name]**
*Client: [client_name]*
*Analyzed period: [DD/MM/YYYY] - [DD/MM/YYYY]*
*(Development hours only)*
```

---

## Project Hours Summary

```
### 📈 Hours Summary

| Metric | Value |
|--------|-------|
| **Allocated hours (Development)** | 65:00 |
| **Hours consumed (period)** | 48:30 |
| **Billable hours** | 44:45 (92%) |
| **Non-billable hours** | 03:45 (8%) |
| **Historical overrun** | -178:45 |
| **Status** | 🔴 **-275%** |
```

### Summary fields

| Field | Source | Description |
|-------|--------|-------------|
| Allocated hours | `project.project.hour.line.hours` | `hours` field from line with `department_id = 4` or global |
| Hours consumed | `sum(account.analytic.line.unit_amount)` | Development employees only in the period |
| Billable hours | `sum(account.analytic.line.billable_unit_amount)` | Development employees only |
| Non-billable hours | `sum(account.analytic.line.unbillable_unit_amount)` | Development employees only |
| Historical overrun | `project.project.hour.line.total_unbillable_hours` | Historical cumulative |

### Status Criteria

| Condition | Status |
|-----------|--------|
| No allocation line | 🔴 No allocation |
| Historical overrun > 30% | 🔴 **-XX%** |
| Historical overrun 1-30% | 🟡 **-XX%** |
| Historical overrun <= 0% | ✅ OK |

---

## Breakdown by Developer

**ONLY Development department employees who have logged hours on the project.**

Sort by total hours (highest to lowest).

### ⚠️ MANDATORY FORMAT - DO NOT MODIFY

**The table MUST have EXACTLY these 5 columns. DO NOT omit any.**

```
### 👥 Hours by Developer

| Developer | Total | Bill. | Non-Bill. | % Bill. |
|-----------|-------|-------|-----------|---------|
| Juan García | 18:30 | 17:00 | 01:30 | 92% |
| María López | 15:45 | 14:30 | 01:15 | 92% |
| Pedro Ruiz | 10:15 | 09:45 | 00:30 | 95% |
| Ana Martín | 04:00 | 03:30 | 00:30 | 88% |
| **TOTAL** | **48:30** | **44:45** | **03:45** | **92%** |
```

### MANDATORY Columns

| # | Column | Format | Description |
|---|--------|--------|-------------|
| 1 | **Developer** | Text | Employee name (Development ONLY) |
| 2 | **Total** | HH:MM | `sum(unit_amount)` of the employee on the project |
| 3 | **Bill.** | HH:MM | `sum(billable_unit_amount)` of the employee |
| 4 | **Non-Bill.** | HH:MM | `sum(unbillable_unit_amount)` of the employee |
| 5 | **% Bill.** | XX% | Billable percentage of total |

---

## Breakdown by Task

**ONLY tasks where Development employees have logged hours.**

Sort by total hours (highest to lowest).

### ⚠️ MANDATORY FORMAT - DO NOT MODIFY

**The table MUST have EXACTLY these 7 columns. DO NOT omit any.**

```
### 📋 Hours by Task

| Task | Planned | Actual | Dev. | Bill. | Non-Bill. | Status |
|------|---------|--------|------|-------|-----------|--------|
| #4521 - Client data migration | 12:00 | 18:30 | +06:30 | 17:00 | 01:30 | 🔴 +54% |
| #4522 - API integration | 08:00 | 10:15 | +02:15 | 09:45 | 00:30 | 🟡 +28% |
| #4523 - Testing | 06:00 | 05:45 | -00:15 | 05:00 | 00:45 | ✅ OK |
| #4524 - Documentation | 04:00 | 04:00 | 00:00 | 03:30 | 00:30 | ✅ OK |
| No task assigned | - | 10:00 | - | 09:30 | 00:30 | ⚠️ |
| **TOTAL** | **30:00** | **48:30** | **+18:30** | **44:45** | **03:45** | |
```

### MANDATORY Columns

| # | Column | Format | Description |
|---|--------|--------|-------------|
| 1 | **Task** | #ID - Name | `#ID - name` of the task |
| 2 | **Planned** | HH:MM or `-` | `project.task.planned_hours` |
| 3 | **Actual** | HH:MM | `sum(unit_amount)` of entries for that task |
| 4 | **Dev.** | +/-HH:MM or `-` | Actual - Planned |
| 5 | **Bill.** | HH:MM | `sum(billable_unit_amount)` |
| 6 | **Non-Bill.** | HH:MM | `sum(unbillable_unit_amount)` |
| 7 | **Status** | See format | Based on deviation from planned |

### Task Status Criteria

| Condition | Status |
|-----------|--------|
| No planned hours and has actual hours | ⚠️ Not estimated |
| Deviation > 30% | 🔴 **+XX%** |
| Deviation 1-30% | 🟡 **+XX%** |
| Deviation <= 0% | ✅ OK |

### Hours without task assigned

If there are timesheet entries with `task_id = false`, show a row "No task assigned" with the total.

---

## Non-Billable Hours Detail

**Only if there are non-billable hours in the period.**

### ⚠️ MANDATORY FORMAT - DO NOT MODIFY

**The table MUST have EXACTLY these 5 columns. DO NOT omit any.**

```
### ⚠️ Non-Billable Hours Detail

| Date | Developer | Task | Hours | Description |
|------|-----------|------|-------|-------------|
| 15/01/2026 | Juan García | #4521 - Migration | 01:00 | Bug fix in import |
| 16/01/2026 | María López | #4522 - API | 00:45 | Refactor requested by client |
| 20/01/2026 | Pedro Ruiz | No task | 00:30 | Internal project meeting |
```

### MANDATORY Columns

| # | Column | Format | Source |
|---|--------|--------|--------|
| 1 | **Date** | DD/MM/YYYY | `account.analytic.line.date` |
| 2 | **Developer** | Text | `account.analytic.line.employee_id[1]` |
| 3 | **Task** | #ID - Name | `account.analytic.line.task_id[1]` or "No task" |
| 4 | **Hours** | HH:MM | `account.analytic.line.unbillable_unit_amount` |
| 5 | **Description** | Text | `account.analytic.line.name` |

---

## Recommended Actions

```
---

💡 **Recommended actions:**
1. Review tasks with > 30% deviation from planned
2. Assign tasks to entries without task (10:00 unassigned)
3. Request hour increase from PM (historical overrun -275%)
```

---

## Generation Process

1. Get project info: `project.project` with indicated ID
2. Get hour allocation: `scripts/get_project_allocations.sh "[ID]"`
3. Get Development employees: `scripts/get_team_employees.sh`
4. Get project timesheets: `scripts/get_project_timesheets.sh <project_id> <date_from> <date_to>`
5. Filter timesheets ONLY from Development employees
6. Get project tasks with hours: group entries by `task_id`
7. For each task, get `planned_hours` from `project.task`
8. Calculate totals and deviations
9. Generate report following the template

---

## Required Scripts

| Script | Usage |
|--------|-------|
| `scripts/get_project_timesheets.sh <project_id> <from> <to>` | Project timesheets |
| `scripts/get_project_allocations.sh "[project_id]"` | Hour allocation |
| `scripts/get_team_employees.sh` | Development employees list (for filtering) |

---

## Notes

- **ALWAYS filter** timesheets by Development employees before calculating totals
- Task planned hours may be 0 (unestimated tasks)
- Entries without `task_id` should be shown as "No task assigned"
- The historical overrun comes from `project.project.hour.line`, it's not recalculated
