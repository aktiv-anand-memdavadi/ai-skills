# Weekly Planning

Technical documentation for planning queries on `planning.slot`.

## Odoo Models

### planning.slot (Planning slot)

| Field | Type | Description |
|-------|------|-------------|
| `start_datetime` | Datetime | Slot start |
| `end_datetime` | Datetime | Slot end |
| `employee_id` | Many2one | Assigned employee |
| `allocated_hours` | Float | Allocated hours (decimal) |
| `state` | Selection | 'draft' / 'published' |
| `name` | Text | Slot note/description |

### Studio Fields (custom)

| Field | Type | Description |
|-------|------|-------------|
| `x_studio_task_id` | Many2one | Linked task (project.task) |
| `x_studio_done` | Boolean | Whether the task is completed |
| `x_studio_task_priority` | Selection | Task priority |

## Calculations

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

```
TODAY = current date
DAY_OF_WEEK = day of the week (1=Monday, 7=Sunday)
MONDAY = TODAY - (DAY_OF_WEEK - 1) days
SUNDAY = MONDAY + 6 days
```

---

## Queries

**Main script**: `scripts/get_planning_slots.sh`
**Template**: `templates/planning.md`

### Weekly tasks

```bash
./scripts/get_planning_slots.sh <employee_id> <week_start>
```

### Pending tasks ("What should I do today?")

```bash
./scripts/get_planning_slots.sh <employee_id> <week_start> true
```

### Get linked task name

If `x_studio_task_id` has a value, query `project.task`:

```bash
./scripts/get_task_details.sh <task_id>
```

---

## Notes

- `state = 'published'` indicates confirmed planning
- `state = 'draft'` indicates draft planning (may change)
- Priority is typically: 0=Normal, 1=High
- If the task comes from `x_studio_task_id`, get the actual name from `project.task`
- Planning is done by weeks, not by days
