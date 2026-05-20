# Report Template & Client Validation

## STEP 5: Technical Report (for the team)

```markdown
# Development Assessment: {Descriptive title}

## Assessment Data
- **Requester**: {name}
- **Odoo Version**: {version}
- **Edition**: Community / Enterprise
- **Date**: {date}

## 1. Request Description
{Clear summary of the functional requirement}

## 2. Alternatives Evaluation

### 2.1 Standard Odoo
{Step 1 result}

### 2.2 Indaws Core
{Step 2 result with modules found}

### 2.3 Studio vs Development
{Step 3 result with criteria}

## 3. Recommendation
**Verdict**: {STANDARD / STUDIO / CORE / DEVELOPMENT}
{Justification}

## 4. Technical Approach (only if DEVELOPMENT)
### 4.1 Architecture
{Modules, models, views, security}

### 4.2 Estimation
| Component | Hours |
|---|---|
| ... | ... |
| **Total** | **XXh** |

### 4.3 Risks
{Identified risks}

## 5. Next Step
{What to do: configure, install Core, create module with odoo-module-creator...}
```

If verdict = DEVELOPMENT → continue AUTOMATICALLY to Step 6.

---

## STEP 6: Client Validation Document

**Runs AUTOMATICALLY when the verdict is DEVELOPMENT.** Do not ask.

This document is for the CLIENT (non-technical person). Use the template `templates/spec_client_validation.md`.

### Writing rules
- **ZERO technical jargon**: Do not use "model", "field", "transient", "QWeb", "inheritance", "wizard", "tree view", "form view", "Many2one", "computed field", "access rights", "record rule"
- **Business language**: "report", "screen", "button", "filter", "column", "list"
- Translations: wizard="assistant", tree view="list view", field="data/column", QWeb report="PDF document"
- **Concrete examples**: ALWAYS with realistic data from the client's context

### Presentation
Generate in Markdown. The consultant reviews before sending to the client.

---

## Strict Rules

### General
- ALWAYS ask for the Odoo version before evaluating
- NEVER recommend development if a standard or Studio alternative exists
- NEVER suggest OCA or third-party modules (only: Standard, Studio, Core, Custom)
- ALWAYS check Indaws Core indices before recommending development
- ALWAYS apply **odoo-classification-guide** rules (Golden Rules first)
- Professional, clear, and direct English. Actionable report.

### Searches
- Changelogs + Core: ALWAYS check (local files, zero cost)
- WebSearch: Only if genuine doubt
- Modules with `auto_install: true` are installed automatically

### Estimations
- Indicative, not commitments. Min-max range, not a fixed number
- Include testing (20-30%). For complex: use `odoo-module-creator` Plan Mode

### Studio
- Consult **odoo-classification-guide** `references/studio-capabilities.md`
- NOT available in Community
- Well-written module with tests > complex Studio configuration

### Content-Collection
- Data in skill `content-collection` from plugin `common-skills@indawsodoo`
- If not found, inform and continue with LLM knowledge
