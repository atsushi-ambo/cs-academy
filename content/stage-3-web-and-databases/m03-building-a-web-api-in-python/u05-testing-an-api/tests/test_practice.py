import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class MakeTestApp(unittest.TestCase):
    def test_crud_and_validation(self):
        client = practice.make_test_app()
        s_bad, _ = client("POST", "/items", {"name": "   "})
        self.assertEqual(s_bad, 422)

        s_create, item = client("POST", "/items", {"name": "Pen"})
        self.assertEqual(s_create, 201)
        self.assertEqual(item, {"id": 1, "name": "Pen"})

        s_list, all_items = client("GET", "/items")
        self.assertEqual(s_list, 200)
        self.assertEqual(all_items, [{"id": 1, "name": "Pen"}])

        s_del, _ = client("DELETE", "/items/1")
        self.assertEqual(s_del, 204)
        s_missing, _ = client("GET", "/items/1")
        self.assertEqual(s_missing, 404)

    def test_isolation_between_apps(self):
        app1 = practice.make_test_app()
        app2 = practice.make_test_app()
        app1("POST", "/items", {"name": "OnlyInApp1"})
        status, items = app2("GET", "/items")
        self.assertEqual(status, 200)
        self.assertEqual(items, [])


class RunCrudContract(unittest.TestCase):
    def test_passes_valid_client_and_fails_broken_client(self):
        store = {}
        seq = [0]

        def valid_client(method, path, body=None):
            if method == "POST" and path == "/items":
                seq[0] += 1
                item = {"id": seq[0], "name": body["name"]}
                store[seq[0]] = item
                return 201, dict(item)
            if path.startswith("/items/"):
                item_id = int(path.split("/")[2])
                if method == "GET":
                    if item_id in store:
                        return 200, dict(store[item_id])
                    return 404, {"error": "not found"}
                if method == "DELETE":
                    if item_id in store:
                        del store[item_id]
                        return 204, None
                    return 404, {"error": "not found"}
            return 404, {"error": "not found"}

        self.assertTrue(practice.run_crud_contract(valid_client))

        def broken_client(method, path, body=None):
            return 200, {"id": 1, "name": "Book"}

        with self.assertRaises(AssertionError):
            practice.run_crud_contract(broken_client)


class HandleWeatherEndpoint(unittest.TestCase):
    def test_validation_success_and_upstream_failure(self):
        called = []

        def fake_ok(city):
            called.append(city)
            return 23

        def fake_down(city):
            raise TimeoutError("upstream timeout")

        self.assertEqual(practice.handle_weather_endpoint("  ", fake_ok), (422, {"error": "city required"}))
        self.assertEqual(called, [])

        self.assertEqual(
            practice.handle_weather_endpoint(" Tokyo ", fake_ok),
            (200, {"city": "Tokyo", "temp_c": 23}),
        )
        self.assertEqual(called, ["Tokyo"])

        self.assertEqual(
            practice.handle_weather_endpoint("Tokyo", fake_down),
            (502, {"error": "upstream unavailable"}),
        )


if __name__ == "__main__":
    unittest.main()
