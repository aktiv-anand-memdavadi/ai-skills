---
name: dev-assessment
description: Evaluates Odoo development requests before writing code. Determines if the functionality exists in standard Odoo, in an Indaws Core module, or can be resolved with Studio. Only when no alternative exists, it plans custom development with technical estimation. Use this skill when the user asks to "evaluate a development", "assess whether development is needed", "analyze a development request", "I need to build a module for X", or for any new functionality request in Odoo.
version: 1.1.0
allowed-tools: [Bash, Read, Write, Glob, Grep, AskUserQuestion, WebSearch, WebFetch]
effort: medium
model: opus
---

# Dev Assessment — Odoo Development Request Evaluation

Evaluates development requests in Odoo before writing code. Applies the anti-code principle: **Standard > Core > Studio > Custom**.

## Agent Routing

| Phase | Model | Why |
|-------|-------|-----|
| Gather requirements | sonnet | Collect info from user |
| Classify and evaluate | **opus** | Judgment: Standard vs Studio vs Custom |
| Generate assessment report | **opus** | Synthesis of findings |

## Core Principle

**The best code is code that is never written.** Exhaust all alternatives before developing:
1. **Standard Odoo** — native functionality in the client's version
2. **Indaws Core** — proprietary module that already solves the case (Core Supremacy)
3. **Odoo Studio** — visual configuration (fields, views, automations)
4. **Custom Development** — only if the 3 above do not apply

## References (read on demand)

| Ref | When to read |
|-----|-------------|
| [references/workflow-steps.md](references/workflow-steps.md) | **Always** — Steps 0-4: info, standard, core, studio/custom, technical approach |
| [references/report-and-validation.md](references/report-and-validation.md) | When generating reports — Step 5 (technical report) + Step 6 (client validation) |
| `templates/spec_client_validation.md` | When writing client validation doc |
| **odoo-classification-guide** skill | Always — Golden rules, decision tree, Studio capabilities, complexity thresholds |
| `content-collection/data/` | Always — Changelogs, Core modules (123+8+15) |

## Quick Start

1. Read [references/workflow-steps.md](references/workflow-steps.md)
2. STEP 0: Gather info (version, functionality, context) [STOP]
3. STEP 1: Search in standard Odoo (changelogs + LLM + web if in doubt)
4. STEP 2: Search in Indaws Core (JSON indices)
5. STEP 3: Classify Studio vs Custom [STOP — present result]
6. STEP 4: Technical approach (only if DEVELOPMENT). **Scan module [SONNET SUBAGENT]:** Launch Agent(model: sonnet, description: "scan module") — invoke odoo-module-scanner on {path}. Output: models, fields, views, security, controllers, JS inventory.
7. STEP 5: Technical report → STEP 6: Client validation (auto if development)

## Prohibitions

- NEVER recommend development if a standard or Studio alternative exists
- NEVER suggest OCA or third-party modules
- NEVER proceed without a confirmed Odoo version
- NEVER use technical jargon in the client validation document

## GOTCHAS
1. **Standard Odoo changes every version** — a feature missing in v17 may exist in v18. Always check target version changelogs.
2. **Indaws Core modules have hidden dependencies** — installing one may pull 5+. Check dependency tree first.
3. **Studio can do more than expected** — automated actions, approval workflows, computed fields via server actions. Don't default to custom dev.
4. **Client says "custom" but means "configuration"** — always verify the actual gap before classifying as development.
5. **Effort estimates without risk contingency are wrong** — always apply 1.2-1.5x factor from odoo-effort-estimator.

For shared ecosystem patterns, see `common:references/shared/`.

## Delegates to

| Skill | Suite | When |
|-------|-------|------|
| odoo-classification-guide | common | Classify Standard/Studio/Core/Custom |
| odoo-effort-estimator | common | Estimate development hours |
| odoo-module-scanner | common | Scan existing module before extending |

## Consumed by

| Skill | Suite | For what |
|-------|-------|----------|
| consultant-daily-planner | consultant | Evaluate dev requests from tasks |

## Related Skills

- **odoo-classification-guide** — Source of truth for classification (golden rules, thresholds, Studio)
- **odoo-module-creator** — To create the module if the verdict is DEVELOPMENT
- **odoo-effort-estimator** — For detailed estimations (shares thresholds with classification-guide)
- **content-collection** — Data: Odoo changelogs, Core module indices
