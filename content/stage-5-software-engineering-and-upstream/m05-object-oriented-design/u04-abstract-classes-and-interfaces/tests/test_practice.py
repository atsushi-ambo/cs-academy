import inspect
import os
import runpy
import tempfile
import unittest
from pathlib import Path

PRACTICE = Path(__file__).resolve().parents[1] / "exercises" / "practice.py"


def submission():
    setup = {}
    for name in ("storage_base", "file_setup"):
        path = PRACTICE.with_name(name + ".py")
        if path.is_file():
            setup.update(runpy.run_path(str(path)))
    return runpy.run_path(str(PRACTICE), init_globals=setup)


def load(name):
    return submission()[name]


def check_storage_contract(case, store):
    case.assertEqual(store.keys(), [])
    case.assertIsNone(store.load("missing"))
    case.assertIs(store.delete("missing"), False)
    store.save("b", "2")
    store.save("a", "1")
    case.assertEqual(store.keys(), ["a", "b"])
    case.assertEqual(store.load("a"), "1")
    store.save("a", "one")
    case.assertEqual(store.load("a"), "one")
    case.assertIs(store.delete("a"), True)
    case.assertIsNone(store.load("a"))
    case.assertEqual(store.keys(), ["b"])


class StorageTests(unittest.TestCase):
    def test_storage_is_abstract(self):
        Storage = load("Storage")
        self.assertTrue(inspect.isabstract(Storage))
        with self.assertRaises(TypeError):
            Storage()

    def test_each_abstract_method_must_be_filled_in(self):
        Storage = load("Storage")
        full = {
            "save": lambda self, key, value: None,
            "load": lambda self, key: None,
            "delete": lambda self, key: False,
            "keys": lambda self: [],
        }
        for missing in full:
            with self.subTest(missing=missing):
                parts = {name: fn for name, fn in full.items() if name != missing}
                Half = type("Half", (Storage,), parts)
                with self.assertRaises(TypeError):
                    Half()
        Whole = type("Whole", (Storage,), dict(full))
        self.assertIsInstance(Whole(), Storage)

    def test_load_or_uses_load_and_keeps_empty_strings(self):
        Storage = load("Storage")
        data = {"a": "1", "empty": ""}
        Fake = type("Fake", (Storage,), {
            "save": lambda self, key, value: None,
            "load": lambda self, key: data.get(key),
            "delete": lambda self, key: False,
            "keys": lambda self: sorted(data),
        })
        store = Fake()
        self.assertEqual(store.load_or("a", "d"), "1")
        self.assertEqual(store.load_or("zz", "d"), "d")
        self.assertEqual(store.load_or("empty", "d"), "")

    def test_concrete_methods_work_for_any_subclass(self):
        Storage = load("Storage")

        class Constant(Storage):
            def save(self, key, value):
                pass

            def load(self, key):
                return "const"

            def delete(self, key):
                return False

            def keys(self):
                return ["x", "y"]

        class Recorder(Constant):
            def __init__(self):
                self.saved = {}

            def save(self, key, value):
                self.saved[key] = value

        self.assertEqual(Constant().load_or("anything", "d"), "const")
        target = Recorder()
        self.assertEqual(Constant().copy_to(target), 2)
        self.assertEqual(target.saved, {"x": "const", "y": "const"})

    def test_copy_to_with_no_keys(self):
        Storage = load("Storage")
        Empty = type("Empty", (Storage,), {
            "save": lambda self, key, value: None,
            "load": lambda self, key: None,
            "delete": lambda self, key: False,
            "keys": lambda self: [],
        })
        self.assertEqual(Empty().copy_to(Empty()), 0)


class MemoryStorageTests(unittest.TestCase):
    def test_follows_the_contract(self):
        check_storage_contract(self, load("MemoryStorage")())

    def test_is_a_storage_with_separate_data(self):
        namespace = submission()
        MemoryStorage, Storage = namespace["MemoryStorage"], namespace["Storage"]
        first = MemoryStorage()
        second = MemoryStorage()
        self.assertTrue(issubclass(MemoryStorage, Storage))
        self.assertIsInstance(first, Storage)
        first.save("a", "1")
        self.assertEqual(second.keys(), [])

    def test_inherited_helpers_work(self):
        MemoryStorage = load("MemoryStorage")
        source = MemoryStorage()
        target = MemoryStorage()
        source.save("a", "1")
        source.save("b", "2")
        self.assertEqual(source.copy_to(target), 2)
        self.assertEqual(target.load("b"), "2")
        self.assertEqual(source.load_or("zz", "d"), "d")
        self.assertEqual(source.keys(), ["a", "b"])


class FileStorageTests(unittest.TestCase):
    def test_follows_the_contract(self):
        FileStorage = load("FileStorage")
        with tempfile.TemporaryDirectory() as root:
            check_storage_contract(self, FileStorage(root))

    def test_values_are_on_disk(self):
        FileStorage = load("FileStorage")
        with tempfile.TemporaryDirectory() as root:
            FileStorage(root).save("web-01", "up")
            self.assertEqual(os.listdir(root), ["web-01"])
            self.assertEqual(FileStorage(root).load("web-01"), "up")

    def test_duck_typing_not_inheritance(self):
        FileStorage = load("FileStorage")
        self.assertEqual(FileStorage.__mro__, (FileStorage, object))
        for name in ("save", "load", "delete", "keys"):
            self.assertTrue(callable(getattr(FileStorage, name, None)), name)

    def test_unsafe_keys_are_rejected_everywhere(self):
        FileStorage = load("FileStorage")
        with tempfile.TemporaryDirectory() as root:
            inner = os.path.join(root, "data")
            os.mkdir(inner)
            store = FileStorage(inner)
            for bad in ("", "..", "../escape", "a/b", "a b", ".hidden", "a\\b"):
                with self.subTest(key=bad):
                    with self.assertRaises(ValueError):
                        store.save(bad, "x")
                    with self.assertRaises(ValueError):
                        store.load(bad)
                    with self.assertRaises(ValueError):
                        store.delete(bad)
            self.assertEqual(os.listdir(root), ["data"])
            self.assertEqual(os.listdir(inner), [])

    def test_round_trip_preserves_text(self):
        FileStorage = load("FileStorage")
        with tempfile.TemporaryDirectory() as root:
            store = FileStorage(root)
            text = "first\r\nsecond\r東京\n"
            store.save("log", text)
            self.assertEqual(store.load("log"), text)

    def test_keys_include_only_valid_files_and_stay_sorted(self):
        FileStorage = load("FileStorage")
        with tempfile.TemporaryDirectory() as root:
            store = FileStorage(root)
            for key in ("c", "a_1", "B", "b-2"):
                store.save(key, key)
            (Path(root) / ".notes").write_text("ignored", encoding="utf-8")
            (Path(root) / "not a key").write_text("ignored", encoding="utf-8")
            (Path(root) / "folder").mkdir()
            self.assertEqual(store.keys(), sorted(["c", "a_1", "B", "b-2"]))


class CountingBackend:
    def __init__(self):
        self.data = {}
        self.loads = 0

    def save(self, key, value):
        self.data[key] = value

    def load(self, key):
        self.loads += 1
        return self.data.get(key)

    def delete(self, key):
        return self.data.pop(key, None) is not None

    def keys(self):
        return sorted(self.data)


class CachedStorageTests(unittest.TestCase):
    def test_follows_the_contract(self):
        CachedStorage = load("CachedStorage")
        check_storage_contract(self, CachedStorage(CountingBackend()))

    def test_writes_go_through_to_backend(self):
        CachedStorage = load("CachedStorage")
        backend = CountingBackend()
        store = CachedStorage(backend)
        store.save("a", "1")
        self.assertEqual(backend.data, {"a": "1"})
        self.assertEqual(store.keys(), ["a"])

    def test_cached_loads_skip_the_backend(self):
        CachedStorage = load("CachedStorage")
        backend = CountingBackend()
        backend.data["a"] = "1"
        store = CachedStorage(backend)
        self.assertEqual(store.load("a"), "1")
        self.assertEqual(store.load("a"), "1")
        self.assertEqual(backend.loads, 1)
        store.save("b", "2")
        self.assertEqual(store.load("b"), "2")
        self.assertEqual(backend.loads, 1)

    def test_misses_are_not_cached(self):
        CachedStorage = load("CachedStorage")
        backend = CountingBackend()
        store = CachedStorage(backend)
        self.assertIsNone(store.load("late"))
        backend.data["late"] = "now"
        self.assertEqual(store.load("late"), "now")

    def test_delete_clears_cache_and_backend(self):
        CachedStorage = load("CachedStorage")
        backend = CountingBackend()
        store = CachedStorage(backend)
        store.save("a", "1")
        self.assertEqual(store.load("a"), "1")
        self.assertIs(store.delete("a"), True)
        self.assertIsNone(store.load("a"))
        self.assertIs(store.delete("a"), False)
        self.assertEqual(backend.data, {})

    def test_wrappers_can_nest(self):
        CachedStorage = load("CachedStorage")
        backend = CountingBackend()
        outer = CachedStorage(CachedStorage(backend))
        outer.save("a", "1")
        self.assertEqual(outer.load("a"), "1")
        self.assertEqual(backend.loads, 0)


if __name__ == "__main__":
    unittest.main()
