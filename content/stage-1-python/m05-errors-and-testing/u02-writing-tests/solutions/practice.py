def build_fee_checks(unittest, target):
    class Checks(unittest.TestCase):
        def test_empty(self):
            self.assertEqual(target(0), 0)

        def test_last_low_fee(self):
            self.assertEqual(target(5), 2)

        def test_first_high_fee(self):
            self.assertEqual(target(6), 4)

    return Checks


def build_slot_checks(unittest, target):
    class Checks(unittest.TestCase):
        def test_available(self):
            self.assertEqual(target(0), 4)
            self.assertEqual(target(1), 3)
            self.assertEqual(target(4), 0)

        def test_below_zero(self):
            with self.assertRaises(ValueError):
                target(-1)

        def test_above_capacity(self):
            with self.assertRaises(ValueError):
                target(5)

    return Checks


def build_host_checks(unittest, target):
    class Checks(unittest.TestCase):
        def test_names(self):
            for hosts, expected in [
                ([], []),
                ([""], []),
                (["api"], ["api"]),
                (["db", "", "db", "api"], ["db", "db", "api"]),
            ]:
                with self.subTest(hosts=hosts):
                    before = hosts[:]
                    actual = target(hosts)
                    self.assertEqual(actual, expected)
                    self.assertEqual(hosts, before)

    return Checks
