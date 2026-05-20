# Task Information

Technical documentation for task detail queries.

## Odoo Models

### project.task (Task)

| Field | Type | Description |
|-------|------|-------------|
| `name` | Char | Task name |
| `description` | Html | Detailed description |
| `project_id` | Many2one | Project |
| `stage_id` | Many2one | Current stage |
| `priority` | Selection | Priority (0=Normal, 1=High) |
| `date_deadline` | Date | Deadline |
| `planned_hours` | Float | Planned hours |
| `effective_hours` | Float | Actual hours |
| `remaining_hours` | Float | Remaining hours |
| `user_ids` | Many2many | Assigned users |

### Studio Fields

| Field | Type | Description |
|-------|------|-------------|
| `x_studio_review_user_id` | Many2one | User who assigned/will review the task |

### mail.message (Chatter)

| Field | Type | Description |
|-------|------|-------------|
| `model` | Char | Related model |
| `res_id` | Integer | Record ID |
| `body` | Html | Message content |
| `author_id` | Many2one | Author |
| `date` | Datetime | Date |
| `message_type` | Selection | Message type |

---

## Queries

**Main script**: `scripts/get_task_details.sh`
**Template**: `templates/task-info.md`

### Task details

```bash
./scripts/get_task_details.sh <task_id>
```

### Details with chatter

```bash
./scripts/get_task_details.sh <task_id> true
```

### Current task (from planning)

First get current slot:
```bash
./scripts/get_planning_slots.sh <employee_id> <week_start> true
```

Extract `task_id` from `x_studio_task_id[0]` and query details.

---

## Processing

### Clean HTML from description

The `description` field comes in HTML. Extract text only:
- Remove HTML tags
- Convert `<br>` and `</p>` to line breaks
- Remove extra spaces

### Filter chatter messages

**Include:**
- `message_type = 'comment'` → User comments
- `message_type = 'email'` → Received emails

**Ignore (automatic messages):**
- Stage change notifications
- Automatic assignments
- System messages

---

## Notes

- `x_studio_review_user_id` is who can provide context if information is missing
- If `planned_hours = 0` and `effective_hours > 0`, the task was not estimated
- Negative `remaining_hours` indicates the planned hours have been exceeded
