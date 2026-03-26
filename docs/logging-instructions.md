# Logging After Big Changes

## Purpose

Maintain a clear record of significant changes made to the project. This helps with debugging, accountability, and understanding the project's evolution.

## When to Log

Create a log entry after any **big change**, including:

- New features or modules added
- Major refactors or architectural changes
- Database schema changes
- Dependency upgrades or removals
- Configuration changes that affect behavior
- Bug fixes that alter core logic
- API endpoint additions or modifications

## How to Log

1. Open (or create) the `CHANGELOG.md` file in the project root.
2. Add a new entry at the top with the following format:

```markdown
## [YYYY-MM-DD] - Brief Title

**Author:** Your Name
**Type:** Feature | Fix | Refactor | Config | Database | Dependency

### Description

Short summary of what changed and why.

### Files Affected

- `path/to/file1`
- `path/to/file2`

### Notes

Any additional context, known issues, or follow-up tasks.
```

3. Save and commit the changelog together with the related changes.

## Best Practices

- Write the log **immediately** after the change, not later.
- Be specific — describe *what* changed and *why*, not just "updated code."
- Keep descriptions concise but informative enough for someone unfamiliar with the change.
- Group related changes into a single log entry rather than creating multiple small ones.
- Reference issue or ticket numbers when applicable.
