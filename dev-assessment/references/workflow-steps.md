# Workflow Steps — Detailed Reference

## STEP 0: Information Gathering [STOP]

**NEVER proceed without gathering ALL necessary information.**

Use `AskUserQuestion` to obtain:

1. **Odoo version**: 14.0-19.0 (determines available features)
2. **Functionality description**: What the client needs, business problem, Odoo area
3. **Context** (if available): Community/Enterprise, Studio available, Core modules installed, analysis document

If the user provides all info at once, DO NOT ask again. **STOP** and wait for response.

---

## STEP 1: Standard Odoo Search

### 1.1 Check Changelogs
Read `content-collection/data/odoo-changelogs.md`. Search in the client's version AND later versions.

### 1.2 LLM Knowledge
Evaluate: standard features, little-known advanced configurations, module combinations.

Frequently unknown features: server actions, no-code automations, Studio computed fields, multi-level price lists, customizable portal, multi-level approvals (v18+), electronic signature (Enterprise).

### 1.3 Web Search (if needed)
Only if there is genuine doubt: `site:odoo.com/documentation/{version} {functionality}`

### 1.4 Result
- **COVERED**: Exists in standard → END
- **PARTIALLY**: Something missing → Step 2
- **NOT COVERED** → Step 2

---

## STEP 2: Indaws Core Search

### 2.1 Check Indices
Read from the `content-collection` skill:
- `data/indaws-odoo-modules.json` (123 core modules)
- `data/indaws-odoo-enterprise-modules.json` (8 enterprise)
- `data/vertical-odoo-inbuilt-modules.json` (15 construction)

Search by: technical name, description, dependencies, category, version availability.

### 2.2 Result
- **COVERED BY CORE** → END
- **PARTIALLY** → Step 3
- **NOT COVERED** → Step 3

---

## STEP 3: Studio vs Development Evaluation [STOP]

Consult **odoo-classification-guide**:
- `references/golden-rules.md` — Mandatory rules (ALWAYS evaluate first)
- `references/classification-rules.md` — Complete decision tree
- `references/studio-capabilities.md` — Studio vs Development thresholds by version
- `references/complexity-thresholds.md` — Minor/Standard/Complex

### Classification
- STUDIO: resolve with Studio → generate instructions, END
- CUSTOM MINOR: <2 days
- CUSTOM STANDARD: 2-5 days
- CUSTOM COMPLEX: >5 days

**STOP**: Present results from Steps 1-3. If DEVELOPMENT, continue to Step 4.

---

## STEP 4: Technical Approach

### 4.1 Architecture
Modules to create (`indaws_*`), new/extended models, views, security, dependencies, demo data.

### 4.2 Estimation

| Component | Typical Hours |
|---|---|
| Simple new model (5-10 fields) | 2-4h |
| Complex new model (>15 fields) | 4-8h |
| Model extension (3-5 fields) | 1-2h |
| Basic form+list view | 1-2h |
| Complex form view | 2-4h |
| Custom kanban view | 2-3h |
| Wizard | 2-4h |
| PDF report (QWeb) | 3-6h |
| Security (groups+rules) | 1-2h |
| Unit tests | 20-30% of development |
| JS/OWL component | 4-12h |
| External API integration | 8-20h |

### 4.3 Risks
Upgradability, critical dependencies, performance, testing complexity, discarded alternatives.
