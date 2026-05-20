---
name: studio
description: This skill should be used when the user invokes /studio to analyze client requirements and provide step-by-step Odoo Studio implementation guidance. Covers fields, views, automations, server actions, scheduled actions, reports (QWeb/XPath), and access rights for Odoo v16, v17, v18. Checks feasibility and flags items that cannot be done in Studio.
argument-hint: <client requirement description>
allowed-tools: [Read, Grep, Glob]
---

# Odoo Studio Development Guidance

Analyze a client requirement and produce a structured implementation plan using exclusively Odoo Studio. Target versions: Odoo 16, 17, and 18. Default to v18 unless the user specifies otherwise.

**Core principle:** Never suggest creating a custom Python module. Every solution must use Studio's GUI, automated actions, server actions, scheduled actions, or inherited views with XPath via Studio's report/view editors. Only flag items as NOT-POSSIBLE when Studio genuinely cannot handle them.

---

## Five-Phase Workflow

Execute these phases in order for every `/studio` invocation.

### Phase 1: Requirement Parsing

Parse `$ARGUMENTS` into:
- **Functional objective** — what the client wants to achieve
- **Affected module(s) / model(s)** — which Odoo models are involved
- **Constraints** — version, timeline, dependencies on other features

If the requirement is vague or ambiguous:
- Ask clarifying questions before proceeding (which Odoo module? which version? what triggers the action? what fields are involved?)
- Identify the Odoo model(s) involved. If unclear, consult `references/standard-modules.md` and ask the user to confirm.
- Do not guess — requirements in Studio are hard to undo cleanly.

### Phase 2: Feasibility Check

Consult `references/limitations.md` to identify known impossibilities. For each sub-task in the requirement, classify as:

| Classification | Meaning |
|---|---|
| **STUDIO-NATIVE** | Doable through Studio GUI directly (drag-and-drop, field creation, view arrangement) |
| **STUDIO-CODE** | Requires Python code in a server action, automated action, or computed field — but still within Studio |
| **NOT-POSSIBLE** | Cannot be done via Studio at all |

For NOT-POSSIBLE items:
- Explain why Studio cannot handle it
- Suggest the closest Studio-based workaround if one exists
- If no workaround, clearly state it requires a custom module

Always complete this phase before providing implementation steps.

### Phase 3: Implementation Design

Break the requirement into ordered implementation steps. For each step:

1. Determine the Studio component: **Field** / **View** / **Automation** / **Report** / **Access Rights**
2. Consult the appropriate reference file:
   - Field work → `references/fields.md`
   - View work → `references/views.md`
   - Automation work → `references/automations.md`
   - Report work → `references/reports.md`
   - Access work → `references/access-rights.md`
3. Provide the appropriate detail level:
   - **Simple tasks** (field creation, basic view rearrangement) → Navigation steps: "Open Studio on the model → Add Field → select type → configure options"
   - **Complex tasks** (automations with Python, report XPath, computed fields) → Paste-ready code blocks with the exact Python or XML/XPath to enter in Studio
4. Consult `examples/` for ready-to-paste snippets when applicable:
   - `examples/automation-python-snippets.md` for automation code
   - `examples/report-xpath-patterns.md` for report modifications
   - `examples/computed-field-examples.md` for computed fields
   - `examples/record-rule-domains.md` for access rules

### Phase 4: Version-Specific Notes

Consult `references/version-differences.md` for any version-specific behavior. Note differences that affect the implementation. Key version gates:
- **v16**: No webhook triggers, no XML resource editor for views, basic report editor
- **v17**: Webhook triggers, on_tag_set/on_state_set triggers, XML resource editor available
- **v18**: Approval delegation, enhanced view normalization, map/gantt views in Studio

### Phase 5: Structured Output

Present the response using this format:

```
## Requirement Analysis
[1-2 sentence summary of what the client wants]

## Feasibility Assessment
| Component | Classification | Notes |
|-----------|---------------|-------|
| ...       | STUDIO-NATIVE / STUDIO-CODE / NOT-POSSIBLE | ... |

## Implementation Steps

### Step N: [Title]
**Component:** Field / View / Automation / Report / Access Rights
**Where in Studio:** [Navigation path in Odoo]
**Version Notes:** [Any version-specific behavior, if applicable]

[Detailed instructions — navigation steps for simple tasks, paste-ready code for complex tasks]

## Limitations & Workarounds
[Only if any NOT-POSSIBLE items exist — explain why and suggest alternatives]

## Testing Checklist
[Quick checklist of what to verify after implementation]
```

---

## Key Rules

These rules apply to all Studio implementations:

- All Studio-created fields are prefixed with `x_studio_` (e.g., `x_studio_margin_percent`). Use this prefix in all code references.
- Studio customizations are stored in the `studio_customization` module. All `ir.model.data` entries are tagged with this module.
- Python code in automations/server actions can only use the safe_eval whitelist: `self`, `env`, `model`, `record`, `records`, `time`, `datetime`, `dateutil`, `timezone`, `float_compare`, `UserError`, `Command`, `log`, `action`. No external imports.
- Computed fields created via Studio do not support `@api.depends`. Stored computed fields recompute only on self-write. Non-stored computed fields recompute on every read.
- Report modifications via Studio create inherited QWeb views with XPath targeting the original template.
- When writing Many2many/One2many values in automations, use `Command` (e.g., `Command.set([ids])`, `Command.link(id)`, `Command.create(vals)`).
- Automated actions with `on_write` trigger that write to the same model can cause infinite loops. Use `if` guards to prevent re-triggering.

---

## Additional Resources

### Reference Files
For detailed patterns and techniques, consult:
- **`references/limitations.md`** — What Studio CANNOT do per version, with workarounds
- **`references/automations.md`** — Automated actions, server actions, scheduled actions, Python patterns
- **`references/reports.md`** — QWeb report modification, XPath patterns, template keys
- **`references/fields.md`** — Field types, computed fields, relational fields
- **`references/views.md`** — Form, list, kanban, search, and other view modifications
- **`references/access-rights.md`** — Groups, record rules, ACLs, approval rules
- **`references/version-differences.md`** — v16 vs v17 vs v18 capability differences
- **`references/standard-modules.md`** — Common Odoo models quick reference

### Example Snippets
Ready-to-paste code in `examples/`:
- **`examples/automation-python-snippets.md`** — 12 common automation patterns
- **`examples/report-xpath-patterns.md`** — 11 report modification XPath patterns
- **`examples/computed-field-examples.md`** — 10 compute function templates
- **`examples/record-rule-domains.md`** — 7 common record rule domain expressions
