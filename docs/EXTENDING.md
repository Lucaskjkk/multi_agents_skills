# Extending the system

## Add a specialist

1. Add an entry under `specialists` in `core/policy.json`.
2. Add a selection rule for it in each workflow. Add a new trait and `trait_hints` if needed.
3. If it should get a draft task, add that in `draft_tasks` in `scripts/teamctl.py`.
4. Create `skills/<id>/SKILL.md` with the same sections as the others and link it from `SKILL.md`.
5. Add or update a scenario in `tests/scenarios/`.
6. Run `python3 scripts/install.py generate` and the tests.

## Add a workflow

Add it to `workflows` and `routing` in the policy, write `workflows/<id>.md`, link it from `SKILL.md`, and regenerate.

## Tune behavior

`default_mode`, `max_parallel`, `max_attempts` and the selection rules all live in `core/policy.json`. Regenerate after editing.

## Behavioral evaluation

The automated suite checks the control plane and the structure of the instructions. To evaluate a particular model and harness, give it the requests in `tests/scenarios/` in an empty repository and compare `project-context/state.json` with the expectations.

## Rebuild the download

Run `python3 scripts/package.py` and commit `dist/ai-engineering-team.zip`. The tests fail if the ZIP is out of date.
