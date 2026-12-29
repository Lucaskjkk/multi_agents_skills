# Sample project

A completed run for "Build an in-memory inventory library with no database and no frontend", in supervised mode with sequential execution.

- `app/` holds the library and its tests.
- `project-context/` holds the shared documents, the ledger (`state.json`) and check logs.

The context was produced by driving `scripts/teamctl.py` through every phase. The two checks were really executed. The approvals and handoffs are illustrative, and all tasks are recorded as inline because no subagents were launched.

Notice that `DATABASE_SCHEMA.md` is marked not applicable and that the orchestrator performs the baseline security check, since no security specialist was warranted.

```bash
python3 app/inventory.py
python3 -m unittest discover -s app
```
