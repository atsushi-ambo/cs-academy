from unittest import TestCase

from app.content import load_catalog

from .content_runs import (
    check_journey,
    check_outputs,
    journey_runs,
    local_journey,
    output_jobs,
    parallel,
    run_local,
)


class LocalContentTest(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalog = load_catalog()

    def test_predictions_and_parsons_match_python(self):
        jobs = list(output_jobs(self.catalog, self.catalog.play))
        results = parallel(lambda _, source, __: run_local({"source": source, "stdin": ""}), jobs)
        check_outputs(self, jobs, results)

    def test_starters_fail_solutions_pass_and_try_edits_print(self):
        runs = list(journey_runs(self.catalog, self.catalog.play))
        check_journey(self, runs, local_journey(self.catalog, runs))
