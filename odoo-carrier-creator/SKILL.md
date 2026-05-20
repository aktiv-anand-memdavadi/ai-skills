---
name: odoo-carrier-creator
description: Use this skill when the user needs to create new Odoo delivery carrier modules (versions 16.0-19.0) that integrate with external shipping providers (transport companies). Activates for tasks involving carrier API integration, implementing send_shipping/rate_shipment/get_tracking_link/cancel_shipment methods, creating request service classes, extending delivery.carrier and stock.picking models, and following Odoo's dynamic dispatch pattern for delivery providers. Handles the full workflow from provider API analysis to module creation with proper package handling, label generation, and tracking URL support.
version: 1.1.0
allowed-tools: [Bash, Read, Write, Edit, Glob, Grep, AskUserQuestion, EnterPlanMode]
effort: high
model: opus
---

# Odoo Carrier Creator Skill

**Document ID:** DEV-SKILL-009 | **Classification:** Critical Technical Know-How

Creates Odoo delivery carrier modules integrating with external shipping provider APIs. Encapsulates the 3-layer module system (`delivery` -> `stock_delivery` -> `delivery_<provider>`), the dynamic dispatch pattern (`getattr` + `delivery_type`), the request service class pattern, and all required interface contracts.

## Agent Routing

| Phase | Model | Why |
|-------|-------|-----|
| Gather carrier API specs | sonnet | Read documentation |
| Design module architecture | **opus** | API integration design |
| Generate module code | **opus** | Carrier-specific implementation |
| Validate | sonnet | Check naming, structure |

Every carrier module implements **4 mandatory methods** with strict return signatures. This skill ensures generated code follows Odoo's native patterns (FedEx REST, Sendcloud, DHL REST, UPS REST, etc.).

## Reference Files

| File | Content |
|------|---------|
| [carrier-architecture.md](references/carrier-architecture.md) | 3-layer system, model fields, dispatch pattern, DeliveryPackage/DeliveryCommodity |
| [api-contracts.md](references/api-contracts.md) | Complete method signatures for all 4 mandatory + optional methods |
| [provider-patterns.md](references/provider-patterns.md) | REST/SOAP patterns, request class templates, auth retry, extended features (POD, pickup, manifest) |
| [workflow-steps.md](references/workflow-steps.md) | Steps 0-4: info gathering, plan mode, analysis, module creation templates, validation |
| [module-structure.md](references/module-structure.md) | Directory layout, master data file rules, cron template |
| [common-pitfalls.md](references/common-pitfalls.md) | 18 pitfalls: architecture, API, labels, state tracking, error handling, version-specific |

## Quick Start

1. **Read** [workflow-steps.md](references/workflow-steps.md) -- follow Steps 0-4 sequentially
2. **Read** [carrier-architecture.md](references/carrier-architecture.md) if unfamiliar with Odoo's delivery system
3. **Read** [api-contracts.md](references/api-contracts.md) for exact method signatures
4. **Read** [provider-patterns.md](references/provider-patterns.md) for the request class and implementation patterns
5. **Read** [module-structure.md](references/module-structure.md) for directory layout
6. **Read** [common-pitfalls.md](references/common-pitfalls.md) before final validation

## When to Use

- Create a new delivery carrier module for a shipping provider
- Integrate Odoo with a transport company API (REST, SOAP, or other)
- Implement shipping label generation, tracking, or rate calculation
- Extend an existing carrier module with new features
- Understand Odoo's delivery carrier architecture

## Execution Sequence

```
STEP 0: Information Gathering (AskUserQuestion) -- NEVER skip
STEP 0.5: Plan Mode (optional, if API analysis needed)
STEP 1: Analysis + Propose Plan -- CONFIRMATION REQUIRED
  - Scan existing carriers: **Scan module [SONNET SUBAGENT]:** Launch Agent(model: sonnet, description: "scan module") — invoke odoo-module-scanner on {path}. Output: models, fields, views, security, controllers, JS inventory.
  - Read version patterns: **Load API ref [SONNET SUBAGENT]:** Launch Agent(model: sonnet, description: "load API ref v{version}") — read odoo-version-api-reference v18-base/{topics} + diffs/v{version}-diff.md if != v18. Output: filtered API summary.
STEP 2: Module Creation (manifest, init, request class, carrier model, views, data)
STEP 3: Implementation Details (state tracking, fallbacks, labels, packages, auth retry)
STEP 4: Final Validation (structure, contracts, security, version-specific)
```

## Gotchas (Top 5)

1. **`ondelete` on `selection_add`** -- always define uninstall behavior for delivery_type
2. **`sudo()` for credentials** -- API keys use `groups="base.group_system"`
3. **Multi-package handling** -- `send_shipping` pickings may have multiple packages
4. **Auth token expiry** -- implement retry logic in `_send_request()` for session-based carriers
5. **Double base64 labels** -- some carriers (Correos Express) require `b64decode(b64decode(data))`

See [common-pitfalls.md](references/common-pitfalls.md) for all 18 pitfalls.

## Prohibitions

- NEVER proceed to implementation without collecting ALL required info (Step 0)
- NEVER skip user confirmation before generating files (Step 1)
- NEVER hardcode API URLs -- use `prod_environment` toggle
- NEVER store credentials without `groups="base.group_system"`
- NEVER use `numbercall` in cron XML (removed in Odoo 18)

See common:references/shared/field-mapping-syntax.md for field types and command tuples.

## Delegates to

| Skill | Suite | When |
|-------|-------|------|
| odoo-version-api-reference | common | Version-specific patterns |
| odoo-module-scanner | common | Scan existing carrier modules |

## Consumed by

None — standalone module creation skill.

## Related Skills

- **odoo-module-creator** -- general module creation standards, naming, coding guidelines
- **odoo-module-upgrader** -- version-specific API differences
- **odoo-version-api-reference** -- version-specific patterns (dispatch, fields, views)
- **odoo-module-scanner** -- analyze existing carrier modules before implementation
- **odoo-code-auditor** -- validate generated carrier module code quality

## Success Criteria

- Module installs without errors
- `delivery_type` selection shows the new provider
- Configuration fields visible when provider selected
- All 4 methods return correct signatures (see [api-contracts.md](references/api-contracts.md))
- Labels attached to pickings, tracking URLs work
- API credentials protected, debug logging functional
