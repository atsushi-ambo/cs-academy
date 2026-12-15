# Writing requirements and user stories in English

## Why
Ambiguous requirements cause teams to build the wrong feature and argue late in the project about what "done" means. Clear user stories and testable acceptance criteria align stakeholders and engineers before coding begins.

## Diagram
```text
stakeholder wish -> user story (who/what/why) -> Given-When-Then criteria -> testable backlog item
```

## Example
```python
story = {
    "role": "reader",
    "goal": "renew a book online",
    "benefit": "avoid late fees after closing hours",
}
print(f"As a {story['role']}, I want to {story['goal']} so that I can {story['benefit']}.")
```

## Common mistakes
- Writing a solution instead of a user goal ("As a user, I want a blue button").
- Using unmeasurable adjectives like "fast", "intuitive", or "user-friendly" without numbers.
- Omitting the "so that" benefit clause, which hides why the work matters.

## Real-world use
In international engineering teams, Jira tickets and GitHub issues use English user stories and Given-When-Then acceptance criteria so product, QA, and developers share one definition of done.

## Summary
State who needs what and why, remove vague words, and attach ordered Given-When-Then acceptance criteria that anyone can test.
