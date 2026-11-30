# At home: see the same data as rows and objects

If you have PostgreSQL, use a local practice database named academy_demo where you can create temporary tables.
psql is its terminal client. If a password prompt appears, remove -h 127.0.0.1 to use the local socket. -X skips startup settings. -q quiets status messages. -A and -t show plain rows.
Use the whole block. The table exists only in this connection and drops at commit.

```sh
psql -X -qAt -v ON_ERROR_STOP=1 -h 127.0.0.1 -d academy_demo <<'SQL'
BEGIN;
CREATE TEMP TABLE nodes (id INTEGER, name TEXT) ON COMMIT DROP;
INSERT INTO nodes VALUES (7, 'web'), (3, 'db');
SELECT id, name FROM nodes ORDER BY id;
COMMIT;
SQL
```

Expect these lines. Try ORDER BY id DESC and predict their new order.

```text
3|db
7|web
```

To see a real ORM, use a scratch folder with Python 3.10 or later.
Run python3 -m venv .venv and .venv/bin/python -m pip install 'SQLAlchemy>=2,<3'.
Save this as map_lab.py and run .venv/bin/python map_lab.py. This example uses in-memory SQLite.

```python
from sqlalchemy import Column, Integer, String, create_engine
from sqlalchemy.orm import Session, declarative_base

Base = declarative_base()

class Node(Base):
    __tablename__ = "nodes"
    id = Column(Integer, primary_key=True)
    name = Column(String)

engine = create_engine("sqlite://")
Base.metadata.create_all(engine)
with Session(engine) as session:
    session.add(Node(id=7, name="web"))
    session.commit()
    node = session.get(Node, 7)
    print(node.id, node.name)
```

Expect 7 web. The class tells the ORM how to map the table. The session fetches by primary key.
Change session.get(Node, 7) to session.get(Node, 8) and print node alone. A missing row gives None.
Save one line of terminal output and explain where the object came from.
