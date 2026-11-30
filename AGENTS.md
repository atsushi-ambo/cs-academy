# CS Academy

- Source of truth: `content/curriculum.yaml` and the unit YAML/asset files define the curriculum, questions, exercises and solutions. `docs/design.md` defines behavior and P0 scope. Follow `docs/sources.md` for attribution and use of external material.
- Done for P0 means a browser user can finish Lists, run Python with their own stdin and pass Docker tests, see a predict card in Review Arena on a later day, see XP and Daily quest progress, take Lists placement, and back up and restore progress.
- Run `make setup`, `make lint`, `make runner-image`, then `make test`. `tests/test_units.py` grades every unit's authored predicts, starters, solutions and try edits with `runner/sandbox.py` as a host process (authored content only, never learner code). `make test-docker` requires Docker; locally it runs the sandbox checks and the Lists, for and recursion units in containers, and with `CI` or `CS_ACADEMY_DOCKER_ALL=1` every unit. `CS_ACADEMY_TEST_WORKERS` sets parallel runs. Unit and integration tests isolate all writes in temporary directories.
- Verify the UI with `make run` at `http://127.0.0.1:4350`. The e2e server uses `127.0.0.1:4356`. Report browser, Docker, TCP and CI verification separately.
- Keep real learning data in the ignored, private `data/` directory. Store dated backups outside the repository. Never pass learner code to an interpreter on the host.
