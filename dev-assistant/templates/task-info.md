# Template: Task Information

Output format for task details.

## Full Information

```
📋 Task: [name]
**Project:** [project]
**Stage:** [stage]
**Priority:** High/Normal
**Deadline:** [DD/MM/YYYY] or "No deadline"

📝 **Description:**
[summarized description, max 500 characters]

💬 **Chatter context:**
- [author] ([date]): [message summary]
- [author] ([date]): [message summary]
- ...

⏱️ **Hours:** [HH:MM] planned | [HH:MM] actual | [HH:MM] remaining
```

### Displayed fields

| Field | Source | Notes |
|-------|--------|-------|
| Name | `project.task.name` | |
| Project | `project.task.project_id[1]` | Project name |
| Stage | `project.task.stage_id[1]` | Stage name |
| Priority | `project.task.priority` | 0=Normal, 1=High |
| Deadline | `project.task.date_deadline` | Format DD/MM/YYYY |
| Description | `project.task.description` | Clean HTML, max 500 chars |
| Planned hours | `project.task.planned_hours` | Format HH:MM |
| Actual hours | `project.task.effective_hours` | Format HH:MM |
| Remaining hours | `project.task.remaining_hours` | Format HH:MM |

### Chatter Processing

Source: `mail.message` with `model = 'project.task'` and `res_id = TASK_ID`

**Include:**
- `message_type = 'comment'` → User comments
- `message_type = 'email'` → Received emails

**Exclude (automatic messages):**
- Stage change notifications
- Automatic assignments
- System messages

## Insufficient Information

When the description is empty or generic and there are no relevant messages:

```
📋 Task: [name]
**Project:** [project]

⚠️ Insufficient information to address this task.
- Description: [empty/generic]
- Chatter: [no relevant messages]

💡 Contact **[x_studio_review_user_id]** for more details about this task.
```

## Notes

- `x_studio_review_user_id` is who can provide context if information is missing
- If `planned_hours = 0` and `effective_hours > 0`, the task was not estimated
- Negative `remaining_hours` indicates the planned hours have been exceeded
