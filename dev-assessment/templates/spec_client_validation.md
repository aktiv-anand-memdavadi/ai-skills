# Functional Specification for Client Validation

Template for generating validation documents that the client can understand and approve.

**WRITING RULES:**
- NON-technical language: the reader is a business manager, not a programmer
- DO NOT use internal Odoo terminology (models, fields, transient, QWeb, etc.)
- DO use the client's business terminology (invoice, product, warehouse, etc.)
- Short and direct sentences
- Examples with real and concrete numbers
- Describe WHAT the user will see and do, not HOW it is technically implemented
- No emojis

---

## Document Structure

```markdown
# {Descriptive title of the functionality}

**Client**: {client name}
**Date**: {date}
**Version**: 1.0
**Status**: Pending validation

---

## 1. What will be done

{Clear description of the functionality in 3-5 sentences. Answers: "What will the
user be able to do that they cannot do today?". Use the client's everyday language.}

## 2. Why it is necessary

{Briefly explain why Odoo does not include this out of the box and why custom
development is needed. Maximum 2-3 sentences. No technical jargon.}

## 3. How it will work step by step

{Describe the complete flow from the user's perspective. Each step should
be a concrete action that the user performs or sees on screen.}

**Step 1**: {user action}
**Step 2**: {what they see on screen / what they select}
**Step 3**: {result}
...

## 4. What information will be displayed

{List the data that the user will see, using business names (not technical field names).
If there is a table or list, describe the columns with an example.}

| {Column 1} | {Column 2} | {Column 3} | ... |
|---|---|---|---|
| {example row 1} | ... | ... | ... |
| {example row 2} | ... | ... | ... |

## 5. Practical example

{Concrete case with realistic data. The client should be able to read this example
and say "yes, this is exactly what I need". Include product names, quantities,
and amounts.}

**Scenario**: {describe the scenario}

**Expected result**: {what the system would display}

## 6. Where to find it in Odoo

{Indicate the exact menu path where the user will find the new functionality.
If there are new buttons or actions, indicate where they will be located.}

- Menu: {menu path}
- {Additional buttons or actions if applicable}

## 7. What is NOT included

{Explicit list of what is out of scope. This is CRITICAL to avoid
misunderstandings. Be very specific.}

- {Exclusion 1}
- {Exclusion 2}
- ...

## 8. Acceptance criteria

{List of verifiable conditions that determine if the development is complete
and correct. Written as statements that can be verified.}

1. {Verifiable criterion 1}
2. {Verifiable criterion 2}
3. ...

---

**To validate this document, please confirm in writing that the content
described matches what you need. If any point is unclear
or needs adjustments, indicate it and we will review it before starting development.**
```

---

## Writing Guide by Section

### Section 1: What will be done
- Start with: "A new functionality will be created that will allow..."
- Maximum 5 sentences
- DO NOT mention modules, models, or technologies

### Section 2: Why it is necessary
- Start with: "Currently, Odoo does not include..."
- Explain the GAP in simple language
- DO NOT use "transient model", "QWeb", "inheritance" or similar

### Section 3: How it will work step by step
- Maximum 5-8 steps
- Each step starts with a user action verb: "Go to...", "Select...", "Click..."
- If there is an assistant/wizard, describe each screen as a step
- Include what happens when the user clicks the final button

### Section 4: What information will be displayed
- Use column names that the user understands (NOT technical field names)
- Always include an example table with 2-3 rows of fictional data
- If there are totals, show them

### Section 5: Practical example
- Use realistic data from the client's industry
- Include product names, quantities, and concrete amounts
- Describe the "before" (current situation) and the "after" (development result)

### Section 6: Where to find it in Odoo
- Menu path with arrows: Menu > Submenu > Option
- If it is a new button on an existing view, indicate on which screen it will appear

### Section 7: What is NOT included
- List a minimum of 2-3 exclusions
- Be very specific: "Does not include export to format X" instead of "Does not include other functionalities"
- Anticipate common misunderstandings

### Section 8: Acceptance criteria
- Write as verifiable statements: "The report shows...", "The user can...", "When exporting to PDF..."
- Include between 4 and 8 criteria
- Cover: main functionality, exports, permissions, displayed data
