import runpy
import unittest
from pathlib import Path

PRACTICE = Path(__file__).resolve().parents[1] / "exercises" / "practice.py"


def load(name):
    return runpy.run_path(str(PRACTICE))[name]


class PortTests(unittest.TestCase):
    def test_valid_values_and_boundaries(self):
        Port = load("Port")
        self.assertEqual(Port(1).value, 1)
        self.assertEqual(Port(65535).value, 65535)
        self.assertEqual(Port(8080).value, 8080)

    def test_invalid_values_are_rejected_in_constructor(self):
        Port = load("Port")
        for bad in (0, -1, 65536, "80", None, 80.5, True, False):
            with self.subTest(value=bad):
                with self.assertRaises(ValueError):
                    Port(bad)

    def test_setter_uses_same_rule_and_keeps_old_value(self):
        Port = load("Port")
        port = Port(80)
        port.value = 443
        self.assertEqual(port.value, 443)
        for bad in (0, 65536, "x", None, 80.0, True):
            with self.subTest(value=bad):
                with self.assertRaises(ValueError):
                    port.value = bad
                self.assertEqual(port.value, 443)

    def test_privileged_boundary(self):
        Port = load("Port")
        self.assertTrue(Port(80).is_privileged())
        self.assertTrue(Port(1023).is_privileged())
        self.assertFalse(Port(1024).is_privileged())
        self.assertFalse(Port(8080).is_privileged())


class ServerTests(unittest.TestCase):
    def test_basic_object(self):
        Server = load("Server")
        web = Server("web01", 80)
        self.assertEqual((web.name, web.port, web.tags), ("web01", 80, ()))
        self.assertEqual(web.address(), "web01:80")

    def test_invalid_name_and_port_in_constructor(self):
        Server = load("Server")
        for name in ("", "   ", None, 5):
            with self.subTest(name=name):
                with self.assertRaises(ValueError):
                    Server(name, 80)
        for port in (0, 65536, "80", None, 80.0, True, False):
            with self.subTest(port=port):
                with self.assertRaises(ValueError):
                    Server("web01", port)

    def test_name_is_read_only(self):
        Server = load("Server")
        web = Server("web01", 80)
        with self.assertRaises(AttributeError):
            web.name = "web02"
        self.assertEqual(web.name, "web01")

    def test_port_setter_validates_and_keeps_old_value(self):
        Server = load("Server")
        web = Server("web01", 80)
        web.port = 8080
        self.assertEqual(web.address(), "web01:8080")
        for bad in (0, 65536, True, 80.0, "80"):
            with self.subTest(port=bad):
                with self.assertRaises(ValueError):
                    web.port = bad
                self.assertEqual(web.port, 8080)

    def test_tags_are_copied_on_the_way_in_and_out(self):
        Server = load("Server")
        given = ["prod", "eu"]
        web = Server("web01", 80, given)
        given.append("evil")
        self.assertEqual(web.tags, ("prod", "eu"))
        view = web.tags
        self.assertIsInstance(view, tuple)
        with self.assertRaises(AttributeError):
            web.tags = ("x",)
        web.add_tag("blue")
        self.assertEqual(view, ("prod", "eu"))
        self.assertEqual(web.tags, ("prod", "eu", "blue"))

    def test_add_tag_rules(self):
        Server = load("Server")
        web = Server("web01", 80)
        web.add_tag("a")
        web.add_tag("a")
        self.assertEqual(web.tags, ("a",))
        for bad in ("", None, 3):
            with self.subTest(tag=bad):
                with self.assertRaises(ValueError):
                    web.add_tag(bad)
        self.assertEqual(web.tags, ("a",))

    def test_objects_do_not_share_tags(self):
        Server = load("Server")
        first = Server("a", 1)
        second = Server("b", 2)
        first.add_tag("x")
        self.assertEqual(second.tags, ())


class EndpointTests(unittest.TestCase):
    def test_fields_and_address(self):
        Endpoint = load("Endpoint")
        ep = Endpoint("web01", 80)
        self.assertEqual((ep.host, ep.port), ("web01", 80))
        self.assertEqual(ep.address(), "web01:80")

    def test_cannot_change(self):
        Endpoint = load("Endpoint")
        ep = Endpoint("web01", 80)
        entries = {ep: "saved"}
        for field, value in (("port", 8080), ("host", "web02"), ("_port", 81)):
            with self.subTest(field=field):
                with self.assertRaises(AttributeError):
                    setattr(ep, field, value)
        self.assertEqual(ep.address(), "web01:80")
        self.assertEqual(entries[ep], "saved")
        self.assertEqual(entries[Endpoint("web01", 80)], "saved")

    def test_equality_and_hash(self):
        Endpoint = load("Endpoint")
        a = Endpoint("web", 80)
        b = Endpoint("web", 80)
        self.assertEqual(a, b)
        self.assertEqual(hash(a), hash(b))
        self.assertNotEqual(a, Endpoint("web", 81))
        self.assertEqual(len({a, b, Endpoint("db", 5432)}), 2)
        self.assertEqual({a: "x"}[b], "x")

    def test_with_port_returns_new_object(self):
        Endpoint = load("Endpoint")
        old = Endpoint("web01", 80)
        new = old.with_port(8080)
        self.assertIsNot(new, old)
        self.assertEqual(new.address(), "web01:8080")
        self.assertEqual(old.address(), "web01:80")

    def test_invalid_ports(self):
        Endpoint = load("Endpoint")
        for port in (0, 65536, "80", None, 80.0, True, False):
            with self.subTest(port=port):
                with self.assertRaises(ValueError):
                    Endpoint("web01", port)
        ep = Endpoint("web01", 80)
        for bad in (0, 65536, True, 80.0, "80"):
            with self.subTest(port=bad):
                with self.assertRaises(ValueError):
                    ep.with_port(bad)
        self.assertEqual(ep.port, 80)
        self.assertEqual(Endpoint("h", 1).port, 1)
        self.assertEqual(Endpoint("h", 65535).port, 65535)


if __name__ == "__main__":
    unittest.main()
