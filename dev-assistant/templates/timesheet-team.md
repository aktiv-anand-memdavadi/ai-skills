# Template: Team Hours Report

Output format for the billable hours report of one or more teams.

## ⚠️ CRITICAL RESTRICTION: DEVELOPMENT ONLY

**The ENTIRE report is EXCLUSIVE to employees from the Development department (`department_id = 4`).**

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
# Use calculate_hours.py for precise calculations
./scripts/get_timesheets.sh 175 2026-01-01 2026-01-31 2>/dev/null | python3 scripts/calculate_hours.py
```

The script returns JSON with:
- Correctly calculated totals
- Automatic validation (billable + unbillable = total)
- Projects with non-billable hours

### Correct calculation example

```
JSON records: [{"unit_amount": 8.0, "billable_unit_amount": 6.0, "unbillable_unit_amount": 2.0}, ...]

Calculation:
- Total = sum(unit_amount) = 8.0 + ... = 147.0
- Billable = sum(billable_unit_amount) = 6.0 + ... = 63.0
- Non-Billable = sum(unbillable_unit_amount) = 2.0 + ... = 84.0

Validation: 63.0 + 84.0 = 147.0 ✅ (matches total)

Result: 147:00 total (63:00 bill. / 84:00 non-bill.) = 42.9% billable
```

---

When the user asks for "team X report" or "teams X, Y, Z report":

### Step 1: Get team ID by name

**⚠️ MANDATORY: If the user gives a team NAME, search for the ID first.**

```bash
./scripts/get_teams.sh Tokyo    # → [{"id": 28, "name": "Tokyo"}]
./scripts/get_teams.sh Monaco   # → [{"id": 33, "name": "Mónaco"}]
```

**Known teams:**
| ID | Name |
|----|------|
| 28 | Tokyo |
| 29 | Roma |
| 30 | Paris |
| 31 | Programación |
| 32 | Servicios |
| 33 | Mónaco |

### Step 2: Get team employees

Once the ID is obtained, use `get_team_employees.sh`:

```bash
./scripts/get_team_employees.sh 28           # One team (Tokyo)
./scripts/get_team_employees.sh "[28,33]"    # Multiple teams
./scripts/get_team_employees.sh              # All Development
```

### Step 3: Filter Development only

The `get_team_employees.sh` script already filters by `department_id = 4` automatically.

NEVER include employees from other departments, even if they belong to the indicated teams.

---

## Header

**One team:**
```
📊 **Team [Team Name] Hours - [Month Year]**
*(Development employees only)*
```

**Multiple teams:**
```
📊 **Teams [Name 1], [Name 2] Hours - [Month Year]**
*(Development employees only)*
```

**Full department:**
```
📊 **Development Hours - [Month Year]**
```

---

## Employee Table

**ONLY employees from the indicated teams who belong to the Development department.**

Sort by % billable (lowest to highest) to highlight issues.

### ⚠️ MANDATORY FORMAT - DO NOT MODIFY

**The table MUST have EXACTLY these 9 columns. DO NOT omit any. DO NOT add extra columns.**

```
| Employee | Logged | Bill. | On time | Non-Bill. | Target | % Bill. | Internal | Status |
|----------|--------|-------|---------|-----------|--------|---------|----------|--------|
| Employee A | 100:50 | 62:55 | 60:00 | 37:55 | 75% | 62% | 28:35 (28%) | 🔴 |
| Employee B | 120:00 | 108:00 | 100:30 | 12:00 | 60% | 90% | 05:00 (4%) | ✅ |
| Employee C | 85:30 | 72:00 | 68:45 | 13:30 | 60% | 84% | 08:00 (9%) | ✅ |
| Employee D | 95:00 | 65:00 | 55:00 | 30:00 | 70% | 68% | 15:00 (16%) | 🔴 |
```

### MANDATORY Columns

| # | Column | Format | Description |
|---|--------|--------|-------------|
| 1 | **Employee** | Text | Employee name (Development ONLY) |
| 2 | **Logged** | HH:MM | Total hours logged in the period |
| 3 | **Bill.** | HH:MM | Billable hours |
| 4 | **On time** | HH:MM | Billable hours logged on time (for bonus) |
| 5 | **Non-Bill.** | HH:MM | Non-billable hours |
| 6 | **Target** | XX% | Employee's target (`effective_hours_pct` × 100) |
| 7 | **% Bill.** | XX% | Billable hours percentage of total |
| 8 | **Internal** | HH:MM (XX%) | Hours on Internal project and its % of total |
| 9 | **Status** | Emoji | ✅ OK / 🟡 WARNING / 🔴 CRITICAL |

**NEVER show tables with fewer columns. NEVER omit the Internal or Target column.**

### Status Criteria

Status is determined by comparing the **actual billable %** vs the **individual target**:

| % Billable vs Target | Status |
|----------------------|--------|
| >= target | ✅ OK |
| target - 10% to target | 🟡 WARNING |
| < target - 10% | 🔴 CRITICAL |

**Example**: If target = 75%:
- >= 75% = ✅ OK
- 65-74% = 🟡 WARNING
- < 65% = 🔴 CRITICAL

**Internal > 25%**: Additional warning, but does NOT change the employee's status.

---

## Team/Teams Summary

```
---

**Summary** *(Development employees only)*:
- Total logged: **401:20**
- Total billable: **307:55** (77%)
- Total non-billable: **93:25** (23%)
- Average % billable: **76%**
```

---

## Detail by Employee

After the summary table, show a detailed breakdown of each employee sorted by status (first 🔴, then 🟡, then ✅).

### ⚠️ MANDATORY FORMAT - DO NOT MODIFY

**Each employee MUST have EXACTLY these fields in this order:**

```
---

### Detail by Employee

**[Employee Name]** [STATUS_EMOJI]

- **Hours:** HHH:MM (HH:MM bill. *(HH:MM on time)* / HH:MM non-bill.)
- **Absences:** X days [vacation] [(dates)]
- **Main projects:** Project1, Project2, Project3
- **Projects with non-billable hours:**
  * Project A: HH:MM non-billable
  * Project B: HH:MM non-billable
- **Adjusted expected hours:** HHH:MM (X working days)
- **Status:** [CRITICAL/WARNING/Meets target] - XX.X% vs target XX%
- **Observation:** [Contextual text explaining the situation]

---

**[Employee Name 2]** [STATUS_EMOJI]

- **Hours:** HHH:MM (HH:MM bill. *(HH:MM on time)* / HH:MM non-bill.)
...
```

### MANDATORY Fields

| # | Field | When to show | Format |
|---|-------|-------------|--------|
| 1 | **Name + Emoji** | ALWAYS | `**Name** ✅/🟡/🔴` |
| 2 | **Hours** | ALWAYS | HH:MM (HH:MM bill. *(HH:MM on time)* / HH:MM non-bill.) |
| 3 | **Absences** | ALWAYS | X days. If 0: "0 days". If any: include dates |
| 4 | **Main projects** | ALWAYS | List of projects (max 5, by hours desc) |
| 5 | **Projects with non-billable hours** | ONLY if any | List with HH:MM non-billable per project |
| 6 | **Adjusted expected hours** | ONLY if absences | HH:MM (X working days) |
| 7 | **Status** | ALWAYS | CRITICAL/WARNING/Meets target with actual % vs target |
| 8 | **Observation** | ONLY if relevant | Explanatory context |

**Note on "On time":** On-time hours are billable hours logged within the deadline (`x_studio_bonus_unit_amount` field). They are shown in *italics* for emphasis. These hours count towards the employee's bonus.

**⚠️ HOUR FORMAT: ALWAYS HH:MM, NEVER decimal.**

### Full example

```
---

### Detail by Employee

**Akash** ✅

- **Hours:** 156:15 (93:50 bill. *(90:00 on time)* / 62:25 non-bill.)
- **Absences:** 0 days
- **Main projects:** HomeServe v18 Migration, Maximice Events, AkuPalma, Ingeniatic
- **Status:** Meets target (60.1% >= 60%)

---

**Brenda** 🔴

- **Hours:** 64:00 (19:35 bill. *(15:00 on time)* / 44:25 non-bill.)
- **Absences:** 6 days vacation (Jan 2-5 and 7-13)
- **Main projects:** Autosur, Almacenes Elite, Leleman (non-bill.)
- **Projects with non-billable hours:**
  * Leleman: 28:00 non-billable
  * Internal training: 12:00 non-billable
- **Adjusted expected hours:** 120:00 (15 working days)
- **Status:** CRITICAL - 30.6% vs target 60%
- **Observation:** High training and internal task load

---

**Laura M. Mantecón** 🔴

- **Hours:** 161:00 (20:52 bill. *(18:30 on time)* / 140:08 non-bill.)
- **Absences:** 0 days
- **Main projects:** Aloxy (Dynapps), Keycoes, Pharmactive, Distribuciones Batoy
- **Projects with non-billable hours:**
  * Aloxy (Dynapps): 70:00 non-billable
  * Keycoes: 02:00 non-billable
  * Pharmactive: 04:00 non-billable
  * Distribuciones Batoy: 02:00 non-billable
- **Status:** CRITICAL - 13.0% vs target 60%
- **Observation:** High dedication to internal Aloxy (Dynapps) project - non-billable

---

**Toni Hermosilla** ✅

- **Hours:** 82:30 (51:10 bill. *(48:00 on time)* / 31:20 non-bill.)
- **Absences:** 6 days vacation (Jan 23-30)
- **Main projects:** Gastraval, MR Adhesivos, Ingeniatic, Distribuciones Batoy, BBVA
- **Adjusted expected hours:** 120:00 (15 working days)
- **Status:** Meets target (62.0% >= 60%)
```

### Observation Criteria

Include observation when:
- Internal project > 25% of total → "High dedication to internal project [name]"
- Many training hours → "High training load"
- Dominant non-billable project → "High dedication to [project] - non-billable"
- Migration/importer → "Significant work on non-billable importers/migrations"

### Generation process

1. Get employees with `scripts/get_team_employees.sh [TEAM_IDS]`
2. For each employee, get timesheets with `scripts/get_timesheets.sh`
3. Get absences with `scripts/get_leaves.sh`
4. Group entries by project to get:
   - Main projects (sorted by total hours)
   - Projects with non-billable hours (only those with `unbillable_unit_amount > 0`)
5. Calculate adjusted expected hours if there are absences
6. Determine status by comparing billable % vs individual target
7. Generate observation if any criteria applies
8. Sort employees: first 🔴, then 🟡, then ✅

---

## Recommended Actions

```
---

💡 **Recommended actions:**
1. Follow up with employees in CRITICAL status
2. Review dedication to non-billable internal projects
3. Validate whether non-billable hours are correct or logging errors
```

---

## Full Department Report

When a full Development department report is requested, group employees by team.

### ⚠️ MANDATORY FORMAT

**Department report structure:**
1. Summary table by team (9 mandatory columns)
2. Subtotal per team
3. Global summary
4. Detail per employee (same format as previous section)

```
📊 **Development Hours - [Month Year]**

## Team [Name 1]
| Employee | Logged | Bill. | On time | Non-Bill. | Target | % Bill. | Internal | Status |
|----------|--------|-------|---------|-----------|--------|---------|----------|--------|
| Employee A | 100:50 | 62:55 | 60:00 | 37:55 | 75% | 62% | 28:35 (28%) | 🔴 |
| Employee B | 120:00 | 108:00 | 100:30 | 12:00 | 60% | 90% | 05:00 (4%) | ✅ |

**Team [Name 1] Subtotal**: 220:50 logged, 76% billable

---

## Team [Name 2]
| Employee | Logged | Bill. | On time | Non-Bill. | Target | % Bill. | Internal | Status |
|----------|--------|-------|---------|-----------|--------|---------|----------|--------|
| Employee C | 95:30 | 80:00 | 75:00 | 15:30 | 60% | 84% | 10:00 (10%) | ✅ |
| Employee D | 85:00 | 65:00 | 60:00 | 20:00 | 70% | 76% | 08:00 (9%) | ✅ |

**Team [Name 2] Subtotal**: 180:30 logged, 80% billable

---

## Global Summary
- Total logged: **401:20**
- Total billable: **315:55** (79%)
- Team with best % billable: **Team [Name 2] (80%)**
- Team with worst % billable: **Team [Name 1] (76%)**

---

### Detail by Employee

[Include detail for ALL employees following the "Detail by Employee" section format]
[Sort by status: first 🔴, then 🟡, then ✅]
```

**Use**: `scripts/get_team_employees.sh` (without argument) to get all Development employees.
