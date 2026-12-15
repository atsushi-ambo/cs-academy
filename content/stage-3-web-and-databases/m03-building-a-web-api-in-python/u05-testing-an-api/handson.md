# Hands-on lab: run an isolated API test suite with unittest

Create a temporary test file and run `python3 -m unittest` to verify happy paths, 404s, and injected failure fakes:

```sh
lab=$(mktemp -d)
cat > "$lab/test_api_lab.py" <<'EOF'
import unittest

def make_app():
    store = {}
    seq = [0]
    def client(method, path, body=None):
        if method == "POST" and path == "/items":
            name = (body or {}).get("name", "").strip()
            if not name:
                return 422, {"error": "name required"}
            seq[0] += 1
            item = {"id": seq[0], "name": name}
            store[seq[0]] = item
            return 201, item
        if method == "GET" and path.startswith("/items/"):
            item_id = int(path.split("/")[2])
            if item_id not in store:
                return 404, {"error": "not found"}
            return 200, store[item_id]
        return 404, {"error": "unknown route"}
    return client

class TestItemsApi(unittest.TestCase):
    def setUp(self):
        self.client = make_app()

    def test_create_and_fetch(self):
        status, item = self.client("POST", "/items", {"name": "Notebook"})
        self.assertEqual(status, 201)
        status2, fetched = self.client("GET", f"/items/{item['id']}")
        self.assertEqual(status2, 200)
        self.assertEqual(fetched["name"], "Notebook")

    def test_isolation_starts_empty(self):
        status, _ = self.client("GET", "/items/1")
        self.assertEqual(status, 404)

if __name__ == "__main__":
    unittest.main()
EOF
python3 -m unittest -v "$lab/test_api_lab.py"
rm -rf "$lab"
```

Verify both tests pass and `test_isolation_starts_empty` sees a clean store (`404`).
