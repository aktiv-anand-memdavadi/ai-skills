# Template: Weekly Planning

Output format for an employee's weekly planning.

## Weekly Tasks

```
📅 Planning week [DD/MM/YYYY] - [DD/MM/YYYY]

| Task | Project | Hours | Priority | Status |
|------|---------|-------|----------|--------|
| [Task name] | [Project] | HH:MM | High/Medium/Low | ✅/⏳ |

**Total:** HH:MM planned | HH:MM completed | HH:MM pending
```

### Columns

| Column | Description |
|--------|-------------|
| **Task** | Task name (from `x_studio_task_id` or slot `name`) |
| **Project** | Project associated with the task |
| **Hours** | `allocated_hours` in HH:MM format |
| **Priority** | `x_studio_task_priority` (High/Medium/Low) |
| **Status** | ✅ if `x_studio_done = true`, ⏳ if `false` |

## Pending Tasks (for "What should I do today?")

Planning is done by weeks. When asked "What do I have today?":
- Show current week tasks that are **not completed**
- Sort by priority descending

```
📋 Pending tasks (current week)

| Task | Project | Hours | Priority |
|------|---------|-------|----------|
| [Name] | [Project] | HH:MM | High |
| [Name] | [Project] | HH:MM | Medium |

You have HH:MM of pending work this week.
```

## No Planned Tasks

```
You have no planned tasks for this week.
```

## Notes on States

| Slot state | Meaning |
|------------|---------|
| `state = 'published'` | Confirmed planning |
| `state = 'draft'` | Draft planning (may change) |

## Priorities

Typical values for `x_studio_task_priority`:
- `0` = Normal
- `1` = High

(Verify exact values in Studio if they differ)
