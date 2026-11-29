import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


def check_versions(case, build, correct, buggy):
    def run(target):
        tests = unittest.defaultTestLoader.loadTestsFromTestCase(build(unittest, target))
        result = unittest.TestResult()
        tests.run(result)
        case.assertGreater(result.testsRun, 0, "Write at least one test_ method.")
        case.assertFalse(result.skipped, "Run the tests without skips.")
        case.assertFalse(result.errors, "A test ended with an error: " + str(result.errors))
        return result

    result = run(correct)
    case.assertTrue(result.wasSuccessful(), "Correct code should pass: " + str(result.failures))
    for label, target in buggy:
        with case.subTest(bug=label):
            result = run(target)
            case.assertTrue(result.failures, "No test caught this bug: " + label)


def fee(pages):
    if pages == 0:
        return 0
    if pages <= 5:
        return 2
    return 4


def fee_charges_empty(pages):
    if pages == 0:
        return 2
    return fee(pages)


def fee_raises_price_early(pages):
    if pages == 5:
        return 4
    return fee(pages)


def fee_raises_price_late(pages):
    if pages == 6:
        return 2
    return fee(pages)


class FeeChecks(unittest.TestCase):
    def test_versions(self):
        check_versions(self, practice.build_fee_checks, fee, [
            ("charges for no pages", fee_charges_empty),
            ("raises price one page too early", fee_raises_price_early),
            ("raises price one page too late", fee_raises_price_late),
        ])


def slots(used):
    if used < 0 or used > 4:
        raise ValueError("used count must be 0 to 4")
    return 4 - used


def slots_allows_negative(used):
    if used < 0:
        return 4 - used
    return slots(used)


def slots_allows_overflow(used):
    if used > 4:
        return 4 - used
    return slots(used)


def slots_counts_used(used):
    slots(used)
    return used


class SlotChecks(unittest.TestCase):
    def test_versions(self):
        check_versions(self, practice.build_slot_checks, slots, [
            ("accepts negative counts", slots_allows_negative),
            ("accepts counts above capacity", slots_allows_overflow),
            ("returns used slots instead of free slots", slots_counts_used),
        ])


def host_names(hosts):
    return [host for host in hosts if host != ""]


def host_invents_a_default(hosts):
    if not hosts:
        return ["unknown"]
    return host_names(hosts)


def host_drops_sole_name(hosts):
    if len(hosts) == 1:
        return []
    return host_names(hosts)


def host_keeps_blanks(hosts):
    return hosts[:]


def host_drops_duplicates(hosts):
    result = []
    for host in host_names(hosts):
        if host not in result:
            result.append(host)
    return result


def host_reverses_order(hosts):
    return host_names(hosts)[::-1]


def host_mutates_input(hosts):
    hosts[:] = host_names(hosts)
    return hosts


class HostChecks(unittest.TestCase):
    def test_versions(self):
        check_versions(self, practice.build_host_checks, host_names, [
            ("invents a name for empty input", host_invents_a_default),
            ("drops a sole name", host_drops_sole_name),
            ("keeps blank names", host_keeps_blanks),
            ("drops duplicates", host_drops_duplicates),
            ("reverses the output", host_reverses_order),
            ("changes the input list", host_mutates_input),
        ])


if __name__ == "__main__":
    unittest.main()
