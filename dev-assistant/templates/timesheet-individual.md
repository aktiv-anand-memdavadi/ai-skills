# Template: Individual Hours Report

Output format for an employee's timesheet report.

---

## ⛔ CALCULATION RULES - NEVER ESTIMATE

**CRITICAL: Calculation errors are UNACCEPTABLE. Follow these rules WITHOUT EXCEPTION.**

### Odoo Fields (account.analytic.line)

| Field | What it is | How to use |
|-------|-----------|------------|
| `unit_amount` | Total hours logged | `sum(unit_amount)` = Total |
| `billable_unit_amount` | BILLABLE hours | `sum(billable_unit_amount)` = Bill. |
| `unbillable_unit_amount` | NON-billable hours | `sum(unbillable_unit_amount)` = Non-Bill. |
| `x_studio_bonus_unit_amount` | On-time hours (for bonus) | `sum(x_studio_bonus_unit_amount)` = On time |

### MANDATORY Rules

1. **NEVER estimate visually** - ALWAYS sum the JSON fields
2. **NEVER round arbitrarily** - Use exact values
3. **NEVER invent data** - Only show what Odoo returns

### MANDATORY Validation

**ALWAYS verify that: `billable + unbillable ≈ total` (tolerance ±0.5h)**

If it does NOT match, there is an ERROR in the calculations. Review before showing the report.

### Recommended calculation script

```bash
./scripts/get_timesheets.sh <employee_id> <from> <to> 2>/dev/null | python3 scripts/calculate_hours.py
```

---

## Header

```
📊 **Timesheets - [Employee Name]**
*[Month Year] ([DD/MM/YYYY] - [DD/MM/YYYY]) - Excludes vacations/holidays*
*Billable hours target: [XX]%* (from hr.employee.effective_hours_pct)
```

## Projects Table

Sort by hours (highest to lowest). Name format: `#ID - Project Name`.

### ⚠️ MANDATORY FORMAT - DO NOT MODIFY

**The table MUST have EXACTLY these 4 columns. DO NOT omit any.**

```
| Project | Hours | Billable | Non-Billable |
|---------|-------|----------|--------------|
| #1 - Internal | 28:35 | 00:00 | **28:35** 🔴 |
| #930 - Gastraval 250h package | 19:45 | 19:45 | 00:00 ✅ |
| #461 - MR Adhesivos | 16:15 | 16:15 | 00:00 ✅ |
```

### MANDATORY Columns

| # | Column | Format | Description |
|---|--------|--------|-------------|
| 1 | **Project** | #ID - Name | Mandatory format with ID and name |
| 2 | **Hours** | HH:MM | Total hours logged on the project |
| 3 | **Billable** | HH:MM | Billable hours |
| 4 | **Non-Billable** | HH:MM + emoji | Non-billable hours with indicator |

### Non-Billable Indicators

| Value | Indicator |
|-------|-----------|
| `00:00` | ✅ |
| Project 100% non-billable (except Internal < 25%) | `**HH:MM** 🔴` |
| Internal project <= 25% | `**HH:MM** 🟡` |

## Totals

```
---

**Totals:**
- Hours logged: **100:50**
- Billable: **62:55** *(58:30 on time)* (62%) 🔴
- Non-billable: **37:55** (38%)
- Target: **75%**
```

**Note on "On time":** On-time hours are billable hours logged within the deadline (`x_studio_bonus_unit_amount` field). They are shown in *italics* for emphasis. These hours count towards the employee's bonus.

### Total Indicators (vs Individual Target)

Status is determined by comparing the **actual billable %** vs the **individual target** (`effective_hours_pct` of the employee):

| % Billable vs Target | Indicator |
|----------------------|-----------|
| >= target | ✅ OK |
| target - 10% to target | 🟡 Warning |
| < target - 10% | 🔴 Critical |

**Example**: If target = 75%:
- >= 75% = ✅ OK
- 65-74% = 🟡 Warning
- < 65% = 🔴 Critical

**Example**: If target = 60%:
- >= 60% = ✅ OK
- 50-59% = 🟡 Warning
- < 50% = 🔴 Critical

## Projects with Non-Billable Hours Table

**IMPORTANT**: Show ALL projects where the employee has logged NON-BILLABLE hours in the period, without exception.

### ⚠️ MANDATORY FORMAT - DO NOT MODIFY

**The table MUST have EXACTLY these 5 columns. DO NOT omit any.**

```
---

### 🔴 PROJECTS WITH NEGATIVE DEVIATION

| Project | Non-Bill. (period) | Allocated | Historical overrun | Status |
|---------|-------------------|-----------|-------------------|--------|
| #442 - Consultoria | 02:30 | - | - | 🔴 No allocation |
| #997 - Ostras Migration | 03:45 | 65:00 | -178:45 | 🔴 **-275%** |
| #1033 - Autosur Analysis | 01:15 | 03:00 | -05:15 | 🔴 **-175%** |
| #462 - Metafrase | 00:30 | 88:00 | -09:15 | 🟡 **-11%** |
| #899 - Eina Activa | 00:15 | 110:00 | -02:30 | 🟡 **-2%** |
| #1003 - ZINCO AI | 00:30 | 13:00 | 00:00 | ✅ OK |
```

### MANDATORY Columns

| # | Column | Format | Description |
|---|--------|--------|-------------|
| 1 | **Project** | #ID - Name | Mandatory format with ID and name |
| 2 | **Non-Bill. (period)** | HH:MM | Non-billable hours in the period |
| 3 | **Allocated** | HH:MM or `-` | Allocated hours, `-` if none |
| 4 | **Historical overrun** | HH:MM or `-` | Cumulative, `-` if none |
| 5 | **Status** | See format | `🔴 No allocation` / `🔴 **-XX%**` / `🟡 **-XX%**` / `✅ OK` |

**Legend:**
- **Non-Bill. (period)**: Non-billable hours logged in the queried period
- **Allocated**: `hours` field from `project.project.hour.line` (Development dept. or global)
- **Historical overrun**: `total_unbillable_hours` field (cumulative)
- **%**: Overrun percentage = (total_unbillable_hours / hours) × 100
- **Status**: 🔴 No allocation / 🔴 >30% overrun / 🟡 1-30% overrun / ✅ OK

### Generation process

1. Get ALL timesheet entries for the employee in the period
2. Group by project and sum `unbillable_unit_amount`
3. Filter projects with non-billable hours > 0
4. For each project, look for its allocation line in `project.project.hour.line`:
   - First look for `department_id = 4` (Development)
   - If not found, use line with `department_id = false` (global)
   - If neither exists → "No allocation"
5. Calculate status based on % historical overrun
6. Sort: "No allocation" first, then by % overrun descending
7. **Exclude**: Internal Project (id=1)

### Project Status Criteria

| Condition | Status |
|-----------|--------|
| No allocation line | 🔴 No allocation |
| Historical overrun > 30% | 🔴 **-XX%** |
| Historical overrun 1-30% | 🟡 **-XX%** |
| Historical overrun <= 0% | ✅ OK |

## Alarms

```
---

### 🚨 ALARMS

| Level | Description |
|-------|-------------|
| 🔴 **CRITICAL** | **Internal** represents 28% of total (>25%) |
| 🔴 **CRITICAL** | **#997 Ostras Migration**: -275% (overrun on allocated hours) |
| 🔴 **CRITICAL** | 5 projects without allocated development hours |
| 🔴 **CRITICAL** | Only 62% billable hours (target: 75%) |
```

## Comparison (only if there were absences)

```
---

**Comparison with/without vacations:**
| Metric | Unfiltered | Filtered |
|--------|-----------|----------|
| Internal | 100:35 (58%) | 28:35 (28%) |
| Total logged | 172:50 | 100:50 |
| % Billable | 36% | 62% |
```
