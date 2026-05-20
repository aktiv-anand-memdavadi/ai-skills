# Template: Weekly Planning Preparation Report

Output format for the weekly planning preparation report for a team.

**Audience**: Team Leader
**Purpose**: Prepare next week's planning by reviewing the previous week
**Frequency**: Weekly (typically Monday morning)

---

## ⚠️ MANDATORY PRELIMINARY STEP: Confirm Dates with the User

**BEFORE generating the report, ALWAYS propose dates and ask for confirmation.**

### Default date calculation

```
TODAY = current date
END_DATE = TODAY (includes today, meetings are usually in the afternoon)
START_DATE = Monday of the current week = TODAY - (day_of_week - 1)
             where Monday=1, Tuesday=2, Wednesday=3, Thursday=4, Friday=5, Saturday=6, Sunday=7
```

**Example**: If TODAY is Thursday 05/02/2026 (day 4 of the week):
- START_DATE = 05 - (4-1) = 05 - 3 = **02/02/2026** (Monday)
- END_DATE = **05/02/2026** (Thursday)

### Message to show the user (use AskUserQuestion)

```
📋 Planning Preparation - Team [Name]

I will generate the report for the current week:
- **From:** [START_DATE] (Monday of this week)
- **Until:** [END_DATE] (today)

Would you like to use these dates or specify a different range?
```

**Options to offer:**
1. **Use proposed dates** - Generate the report with the calculated range
2. **Specify custom dates** - The user specifies start_date and end_date

### If the user chooses custom dates

Request:
- Start date (format DD/MM/YYYY or YYYY-MM-DD)
- End date (format DD/MM/YYYY or YYYY-MM-DD)

### Interaction example

```
User: "prepare planning for the Monaco team"

Assistant (if today is Thursday 05/02/2026):
📋 Planning Preparation - Team Mónaco

I will generate the report for the current week:
- **From:** 02/02/2026 (Monday of this week)
- **Until:** 05/02/2026 (today Thursday)

Would you like to use these dates or specify a different range?

[Use proposed dates] [Specify custom dates]
```

---

## ⚠️ CRITICAL RESTRICTION: DEVELOPMENT ONLY

**The ENTIRE report is EXCLUSIVE to employees from the Development department (`department_id = 4`).**

---

## ⛔ CALCULATION RULES - NEVER ESTIMATE

**CRITICAL: Calculation errors are UNACCEPTABLE. Follow these rules WITHOUT EXCEPTION.**

### Odoo Fields

| Model | Field | What it is |
|-------|-------|-----------|
| `planning.slot` | `x_studio_done` | Whether the planned task is completed |
| `planning.slot` | `allocated_hours` | Hours planned for the task |
| `account.analytic.line` | `unit_amount` | Hours logged |
| `account.analytic.line` | `billable_unit_amount` | Billable hours |
| `account.analytic.line` | `unbillable_unit_amount` | Non-billable hours |
| `hr.leave` | `number_of_days` | Absence days |

### Scripts to use

```bash
# 1. Team employees list
./scripts/get_team_employees.sh <team_id>
# → Get employee_ids for use in other scripts

# 2. ⭐ Team projects (NEW - needed before planning and releases)
./scripts/get_team_projects.sh <team_id>
# → Get project_ids to filter planning and releases

# 3. Uncompleted tasks from previous week (uses employee_ids)
./scripts/get_team_pending_slots.sh "[emp_ids]" <previous_week_monday>

# 4. Team timesheets for previous week
./scripts/get_team_timesheets.sh <team_id> <previous_week_monday> <previous_week_sunday>

# 5. Vacations in the next 30 days (ONLY future: date_from > today, uses employee_ids)
./scripts/get_team_leaves.sh "[emp_ids]" <today+1> <today+30days>

# 6. Hour planning by employee (FILTERED BY TEAM PROJECTS)
./scripts/get_employee_project_planning.sh "[emp_ids]" "[project_ids]" <today> <today+30days>
# → Use project_ids from step 2 to filter only team projects

# 7. Projects with upcoming production release (FILTERED BY TEAM)
./scripts/get_upcoming_releases.sh <team_id> <today> <today+30days>
# → First parameter team_id filters by x_studio_crm_team_id
```

---

## Header

```
📋 **Planning Preparation - Team [Team Name]**
*Previous week: DD/MM/YYYY - DD/MM/YYYY*
*Generated: DD/MM/YYYY (day of the week)*
```

---

## Section 1: Uncompleted Tasks

### ⚠️ MANDATORY FORMAT - DO NOT MODIFY

List of tasks planned for the previous week that are **NOT done** (`x_studio_done = false`), grouped by employee.

```
---

### 🔴 Uncompleted Tasks from Previous Week

Tasks planned for last week that are **NOT done** (`x_studio_done = false`).

#### **[Employee Name 1]**
| Task | Project | Planned hrs. | Task status |
|------|---------|-------------|-------------|
| #XXXX - Task name | Project name | HH:MM | [project.task status] |
| #XXXX - Task name | Project name | HH:MM | [project.task status] |

**Total not completed:** HH:MM

---

#### **[Employee Name 2]**
| Task | Project | Planned hrs. | Task status |
|------|---------|-------------|-------------|
| #XXXX - Task name | Project name | HH:MM | [project.task status] |

**Total not completed:** HH:MM

---

#### **[Employee Name 3]**
*✅ No pending tasks from the previous week*

---
```

### MANDATORY Columns

| # | Column | Format | Description |
|---|--------|--------|-------------|
| 1 | **Task** | #ID - Name | Task ID and name (from `x_studio_task_id`) |
| 2 | **Project** | Text | Project name |
| 3 | **Planned hrs.** | HH:MM | Planned hours (`allocated_hours`) |
| 4 | **Task status** | Text | Current task status in `project.task` |

### Rules

- Sort employees alphabetically
- Within each employee, sort by planned hours (highest to lowest)
- If an employee has no pending tasks, show: `*✅ No pending tasks from the previous week*`
- Task status is obtained from `project.task.stage_id` related to `x_studio_task_id`

---

## Section 2: Previous Week Hours Summary

### ⚠️ MANDATORY FORMAT - DO NOT MODIFY

Table with the hours summary for each team employee during the previous week.

```
---

### ⏱️ Previous Week Hours Summary (DD/MM - DD/MM)

| Employee | Logged | Bill. | On time | Non-Bill. | % Bill. | Target | Status |
|----------|--------|-------|---------|-----------|---------|--------|--------|
| Name A | HH:MM | HH:MM | HH:MM | HH:MM | XX% | XX% | ✅/🟡/🔴 |
| Name B | HH:MM | HH:MM | HH:MM | HH:MM | XX% | XX% | ✅/🟡/🔴 |
| **TEAM TOTAL** | **HH:MM** | **HH:MM** | **HH:MM** | **HH:MM** | **XX%** | - | - |
```

### MANDATORY Columns (8 columns)

| # | Column | Format | Description |
|---|--------|--------|-------------|
| 1 | **Employee** | Text | Employee name |
| 2 | **Logged** | HH:MM | Total hours logged |
| 3 | **Bill.** | HH:MM | Billable hours |
| 4 | **On time** | HH:MM | On-time hours for bonus |
| 5 | **Non-Bill.** | HH:MM | Non-billable hours |
| 6 | **% Bill.** | XX% | Billable percentage |
| 7 | **Target** | XX% | Employee's target |
| 8 | **Status** | Emoji | ✅ OK / 🟡 WARNING / 🔴 CRITICAL |

### Status Criteria

| % Billable vs Target | Status |
|----------------------|--------|
| >= target | ✅ OK |
| target - 10% to target | 🟡 WARNING |
| < target - 10% | 🔴 CRITICAL |

---

## Section 3: Non-Billable Hours Detail

### ⚠️ MANDATORY FORMAT - DO NOT MODIFY

Table with the non-billable hours breakdown by project and employee.

```
---

### 📊 Non-Billable Hours Detail by Project

| Project | Employee | Non-Bill. | Probable reason |
|---------|----------|-----------|-----------------|
| Project A | Name | HH:MM | [Reason] |
| Project B | Name | HH:MM | [Reason] |
```

### MANDATORY Columns

| # | Column | Format | Description |
|---|--------|--------|-------------|
| 1 | **Project** | Text | Project name |
| 2 | **Employee** | Text | Employee name |
| 3 | **Non-Bill.** | HH:MM | Non-billable hours |
| 4 | **Probable reason** | Text | Inferred reason (see table below) |

### Probable Reasons

| Project | Reason |
|---------|--------|
| Internal | Training / meetings |
| Project with exhausted hours | Hours exhausted on project |
| Internal project (no client) | Internal project without client allocation |
| Project with overrun > 30% | Unplanned support / incidents |
| Others | Pending review |

### Rules

- Sort by non-billable hours (highest to lowest)
- Only show projects with >= 01:00 non-billable hours
- Exclude "Internal" project if < 02:00h

---

## Section 4: Recommendations

### ⚠️ MANDATORY FORMAT - DO NOT MODIFY

Automatically generated recommendations based on the data.

```
---

### 💡 Recommendations to Improve Billability

1. **🔴 [Employee Name] (XX% bill.):**
   - [Specific recommendation about project/situation]
   - [Suggested action]

2. **🟡 [Employee Name] (XX% bill.):**
   - [Specific recommendation]

3. **📋 Uncompleted tasks (XX:XX accumulated):**
   - [Recommendation about pending tasks]

4. **⚠️ Projects to watch:**
   - **[Project]**: [Reason for monitoring]
```

### Rules for Generating Recommendations

1. **Employees in red (🔴)**: Always generate recommendation
   - Identify project with most non-billable hours
   - Suggest concrete action (escalate, reassign, review)

2. **Employees in yellow (🟡)**: Generate recommendation if there's a clear pattern
   - Project with exhausted hours → "Escalate to PM to increase hour pool"
   - Many internal hours → "Verify if training can be reduced"

3. **Uncompleted tasks**: If total > 16:00h
   - List the most critical ones (by planned hours)
   - Suggest prioritization

4. **Projects to watch**: Include if:
   - 100% non-billable hours (possible configuration error)
   - Hours exhausted (don't plan more work)
   - Deviation > 50% from estimate

---

## Section 5: Upcoming Vacations (with project conflicts)

### ⚠️ MANDATORY FORMAT - DO NOT MODIFY

Table with **future** team absences in the next 30 days, **including affected projects**.

**⚠️ ONLY show vacations where `date_from > TODAY` (start date after today).**
Do not show current or past vacations.

```
---

### 🏖️ Upcoming Vacations (next 30 days)

| Employee | Dates | Days | ⚠️ Affected Projects |
|----------|-------|------|---------------------|
| Name A | DD/MM - DD/MM | X days | 🔴 **Project X** (HH:MM planned, prod. release DD/MM) |
| Name B | DD/MM | X day | Project Y (HH:MM planned), Project Z (HH:MM planned) |
| Name C | DD/MM - DD/MM | X days | - |

**⚠️ Critical conflicts detected:**
- **[Employee] + [Project]**: Vacation DD-DD/MM with production release on DD/MM. Only X days of margin.

**💡 Recommendations:**
- [Action to mitigate the conflict]
```

### MANDATORY Columns

| # | Column | Format | Description |
|---|--------|--------|-------------|
| 1 | **Employee** | Text | Employee name |
| 2 | **Dates** | DD/MM - DD/MM | Vacation date range |
| 3 | **Days** | X days | Number of days |
| 4 | **⚠️ Affected Projects** | See format | Projects with planned hours overlapping the vacation |

### Affected Projects Format

| Condition | Format |
|-----------|--------|
| Project with prod. release within 3 days after vacation | 🔴 **Name** (HH:MM planned, prod. release DD/MM) |
| Project with prod. release within 7 days after vacation | 🟡 **Name** (HH:MM planned, prod. release DD/MM) |
| Project with planned hours (no upcoming release) | Name (HH:MM planned) |
| No affected projects | `-` |

### Affected Project Detection

For each vacation, search in `project.project.plan.hour.line`:
```python
# Employee X has vacation from DD/MM to DD/MM
affected_projects = search([
    ["employee_id", "=", EMPLOYEE_ID],
    ["date_start", "<=", VACATION_END_DATE],
    ["date_end", ">=", VACATION_START_DATE],
    ["remaining_hours", ">", 0]
])

# For each project, check if it has an upcoming production release
for plan in affected_projects:
    release_date = plan.project_id.x_studio_fecha_prevista_salida_produccin
    if release_date:
        margin_days = (release_date - VACATION_END_DATE).days
        if margin_days <= 3:
            status = "🔴 Critical"
        elif margin_days <= 7:
            status = "🟡 At risk"
```

### Rules

- **ONLY show vacations where `date_from > TODAY`** (do not show current or past vacations)
- Sort by start date (nearest first)
- If no future vacations: `*✅ No vacations scheduled in the next 30 days*`
- Always include "Critical conflicts" section if there are 🔴 projects
- Always include "Recommendations" if there are conflicts

---

## Section 6: Upcoming Production Releases

### ⚠️ MANDATORY FORMAT - DO NOT MODIFY

Table with projects that have production releases in the next 30 days.

```
---

### 🚀 Upcoming Production Releases (next 30 days)

| Project | Release Date | Lead | Planned Hrs. | Remaining Hrs. | Status |
|---------|-------------|------|-------------|----------------|--------|
| Project A | DD/MM/YYYY | Name | HH:MM | HH:MM | 🔴 Critical (vacation DD-DD/MM) |
| Project B | DD/MM/YYYY | Name | HH:MM | HH:MM | 🟡 At risk (vacation DD/MM) |
| Project C | DD/MM/YYYY | Name | HH:MM | HH:MM | ✅ OK |

**Status legend:**
- 🔴 **Critical**: Lead has vacation within 3 days before the release
- 🟡 **At risk**: Lead has vacation within 7 days before the release
- ✅ **OK**: No conflicts detected

**⚠️ Production alerts:**
1. **[Project] (DD/MM)**: [Risk description]
```

### MANDATORY Columns

| # | Column | Format | Description |
|---|--------|--------|-------------|
| 1 | **Project** | Text | Project name |
| 2 | **Release Date** | DD/MM/YYYY | Date from `x_studio_fecha_prevista_salida_produccin` |
| 3 | **Lead** | Text | Employee with most planned hours on the project |
| 4 | **Planned Hrs.** | HH:MM | Total planned hours for the lead |
| 5 | **Remaining Hrs.** | HH:MM | Pending hours (`remaining_hours`) |
| 6 | **Status** | Emoji + text | Status based on vacation conflicts |

### Lead and Status Detection

```python
# For each project with production release
for project in projects_with_release:
    # Find planning for Development employees
    planning = search([
        ["project_id", "=", project.id],
        ["department_id", "=", 4],  # Development only
        ["remaining_hours", ">", 0]
    ])

    # The lead is the employee with the most planned hours
    lead = max(planning, key=lambda p: p.hours)

    # Check if the lead has vacation near the release
    vacations = search([
        ["employee_id", "=", lead.employee_id.id],
        ["date_from", "<=", project.x_studio_fecha_prevista_salida_produccin],
        ["date_to", ">=", project.x_studio_fecha_prevista_salida_produccin - 7 days],
        ["state", "=", "validate"]
    ])

    if vacation within 3 days before:
        status = "🔴 Critical"
    elif vacation within 7 days before:
        status = "🟡 At risk"
    else:
        status = "✅ OK"
```

### Rules

- Sort by release date (nearest first)
- If no projects with upcoming release: `*✅ No production releases scheduled in the next 30 days*`
- Always include "Production alerts" if there are 🔴 or 🟡 projects
- Exclude internal projects (id=1, 100, 279)

---

## Section 7: Checklist

### ⚠️ MANDATORY FORMAT - DO NOT MODIFY

Automatically generated checklist with actions derived from the report.

```
---

### 📝 Weekly Planning Checklist

- [ ] Reassign uncompleted tasks from the previous week
- [ ] [Specific action derived from recommendations]
- [ ] [Specific action derived from vacations]
- [ ] [Other relevant actions]
```

### Rules for Generating Checklist

1. **Always include** if there are pending tasks: "Reassign uncompleted tasks"
2. **Include** one action per employee in red status
3. **Include** escalation actions for projects with exhausted hours
4. **Include** coverage for vacations if there are absences >= 3 days
5. **🔴 URGENT** for each critical vacation-production conflict
6. **Include** status review for at-risk upcoming release projects

---

## Report Generation Process

```
1. Identify team → get team_id with get_teams.sh if needed

2. ⚠️ CONFIRM DATES WITH THE USER (MANDATORY):
   a. Calculate default dates:
      - END_DATE = TODAY (includes today, meetings are usually in the afternoon)
      - START_DATE = Monday of the current week (tasks are planned with Monday's date)
   b. Propose dates to the user with AskUserQuestion
   c. Wait for confirmation or custom dates

3. Calculate additional dates:
   - Today (for vacations)
   - Today + 30 days (for vacations and releases)

4. Get data (ORDER IS IMPORTANT):
   a. Team employees: get_team_employees.sh <team_id>
      → Get employee_ids = [id1, id2, ...]

   b. ⭐ Team projects: get_team_projects.sh <team_id>
      → Get project_ids = [id1, id2, ...]
      → IMPORTANT: Needed BEFORE planning and releases

   c. Pending slots: get_team_pending_slots.sh "[emp_ids]" <week_monday>
      → Uses employee_ids from step 4a (planning.slot has no team_id)

   d. Timesheets: get_team_timesheets.sh <team_id> <start_date> <end_date>

   e. Future vacations: get_team_leaves.sh "[emp_ids]" <today+1> <today+30>
      → Uses employee_ids from step 4a (hr.leave has no team_id)

   f. Project planning (FILTERED BY TEAM):
      get_employee_project_planning.sh "[emp_ids]" "[project_ids]" <today> <today+30>
      → Use project_ids from step 4b to filter only team projects

   g. Projects with production release (FILTERED BY TEAM):
      get_upcoming_releases.sh <team_id> <today> <today+30>
      → Only releases from team projects

5. Process data with calculate_hours.py for each employee

6. Detect vacation-production conflicts:
   a. For each vacation, search for projects with planned hours that overlap
      → Only consider team projects (already filtered in step 4f)
   b. For each project with upcoming release, check lead's vacations
      → Only consider team releases (already filtered in step 4g)
   c. Mark as 🔴 if vacation within 3 days before release
   d. Mark as 🟡 if vacation within 7 days before release

7. Generate each section following the template's EXACT format

8. Generate recommendations based on rules (including conflicts)

9. Generate checklist based on rules (including urgent items for conflicts)
```

---

## Report Triggers

| User phrase | Action |
|-------------|--------|
| "prepare planning" | Generate report |
| "weekly report for team X" | Generate report |
| "how was team X's week?" | Generate report |
| "team pending tasks" | Generate section 1 |
| "review previous week" | Generate report |

---

## Important Notes

1. **Default dates**: Monday of current week until TODAY (tasks are planned with Monday's date)
2. **Always confirm dates**: NEVER generate the report without user confirmation
3. **Generation date**: Typically Monday, but can be any day
3. **Development only**: NEVER include employees from other departments
4. **Hour format**: ALWAYS HH:MM, never decimal
5. **Calculations**: ALWAYS use calculate_hours.py, NEVER estimate
