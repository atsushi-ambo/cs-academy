# Diagrams: sequence, ER, component

## Why
A clear diagram communicates system structure or request flow in seconds where five paragraphs of prose fail. Storing diagrams as text (Mermaid) keeps them version-controlled alongside code.

## Diagram
```text
Time flow       -> Sequence diagram  (Client ->> API ->> DB)
Data model      -> ER diagram        (users 1:N orders)
Service borders -> Component diagram (web -> api -> db, no cycles!)
```

## Example
```mermaid
sequenceDiagram
    Client->>API: POST /orders
    API->>DB: INSERT order
    DB-->>API: order_id
    API-->>Client: 201 Created
```

## Common mistakes
- Putting database schemas, HTTP flows, and deployment boxes all into one messy diagram.
- Drawing diagrams in unversioned image tools that go stale immediately.
- Ignoring circular dependencies between components.

## Real-world use
GitHub and GitLab render Mermaid code blocks natively inside Markdown files, PR descriptions, and design docs.

## Summary
Match each question to the right diagram—sequence for time order, ER for data relationships, component for module boundaries—and validate references and acyclicity.
