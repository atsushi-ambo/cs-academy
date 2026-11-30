# Data access, DAOs, and ORMs

A status page should be able to ask for nodes by zone. One place should own the database details.

## Read a row through a DAO

```text
page -> service -> DAO -> database
             Node <- mapper <- (7, "web", "east")
```

The service calls the DAO. The database returns a row. A mapper inside the DAO can turn the row into a Node.

## Example

```python
import sqlite3

db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE nodes (id INTEGER, name TEXT)")
db.execute("INSERT INTO nodes VALUES (?, ?)", (7, "web"))
print(db.execute("SELECT name FROM nodes WHERE id = ?", (7,)).fetchone())
```

The line is ('web',). This one-column row is a tuple.

## Common mistakes

Bind values rather than adding them to SQL text. Text such as x' OR '1'='1 can rewrite a joined query (SQL injection). A placeholder cannot. Keep a comma in a one-item tuple.
Match the SELECT order to the constructor. Ask for a batch when reading a list with related data.

## Real-world use

Direct SQL helps when you need to tune a report. An ORM helps when you often create and update objects.
A DAO may wrap either one.

## Summary

A DAO gives the rest of the app stable operations. An ORM can handle object mapping inside those operations.
