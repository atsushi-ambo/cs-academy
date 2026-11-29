def build_fee_checks(unittest, target):
    class Checks(unittest.TestCase):
        def test_example(self):
            self.assertEqual(target(3), 2)

    return Checks


def build_slot_checks(unittest, target):
    class Checks(unittest.TestCase):
        def test_example(self):
            self.assertEqual(target(2), 2)

    return Checks


def build_host_checks(unittest, target):
    class Checks(unittest.TestCase):
        def test_one_host(self):
            self.assertEqual(target(["api"]), ["api"])

    return Checks
