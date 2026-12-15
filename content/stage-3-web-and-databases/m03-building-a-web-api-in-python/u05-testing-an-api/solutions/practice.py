def make_test_app():
    items = {}
    next_id = [1]

    def client(method, path, body=None):
        if method == "POST" and path == "/items":
            name = body.get("name") if isinstance(body, dict) else None
            if not isinstance(name, str) or not name.strip():
                return 422, {"error": "name required"}
            item_id = next_id[0]
            next_id[0] += 1
            item = {"id": item_id, "name": name.strip()}
            items[item_id] = item
            return 201, dict(item)

        if method == "GET" and path == "/items":
            return 200, [dict(items[k]) for k in sorted(items)]

        if path.startswith("/items/"):
            raw_id = path[len("/items/"):]
            if not raw_id.isdigit():
                return 404, {"error": "not found"}
            item_id = int(raw_id)
            if method == "GET":
                if item_id not in items:
                    return 404, {"error": "not found"}
                return 200, dict(items[item_id])
            if method == "DELETE":
                if item_id not in items:
                    return 404, {"error": "not found"}
                del items[item_id]
                return 204, None

        return 404, {"error": "not found"}

    return client


def run_crud_contract(client):
    status, created = client("POST", "/items", {"name": "Book"})
    assert status == 201 and created["name"] == "Book"
    item_id = created["id"]

    status, fetched = client("GET", f"/items/{item_id}")
    assert status == 200 and fetched["id"] == item_id and fetched["name"] == "Book"

    status, _ = client("DELETE", f"/items/{item_id}")
    assert status == 204

    status, _ = client("GET", f"/items/{item_id}")
    assert status == 404
    return True


def handle_weather_endpoint(city, fetcher):
    if not isinstance(city, str) or not city.strip():
        return 422, {"error": "city required"}
    clean_city = city.strip()
    try:
        temp = fetcher(clean_city)
    except Exception:
        return 502, {"error": "upstream unavailable"}
    return 200, {"city": clean_city, "temp_c": temp}
