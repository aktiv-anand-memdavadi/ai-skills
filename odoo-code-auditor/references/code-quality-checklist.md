# Code Quality Analysis Checklist

Focus on maintainability, duplication, and code health.

## Code Duplication
- Search for repeated code blocks across files
- Identify similar functions that could be unified
- Check for copy-pasted code with minor variations
- Recommend creating shared utilities/mixins

## Code Complexity
- Identify overly complex methods (>50 lines, deeply nested)
- Look for god classes/models with too many responsibilities
- Check cyclomatic complexity (excessive if/else chains)
- Flag methods with >5 parameters

## Code Maintainability
- Check for magic numbers/strings
- Verify proper error handling
- Look for TODO/FIXME comments
- Assess code readability

## Documentation Quality
- Check for docstrings in models and methods
- Verify README.md existence and quality
- Look for inline comments explaining complex logic
- Check if manifest has proper description

## Code Organization
- Proper separation of concerns
- Logical file structure
- Appropriate use of inheritance vs composition
- Module dependencies (tight coupling issues)
