import contextlib
import io
import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
sys.dont_write_bytecode = True
import teamctl as tc  # noqa: E402

SCENARIOS = [json.loads(p.read_text()) for p in sorted((ROOT / "tests" / "scenarios").glob("*.json"))]


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.repo = Path(self.tmp.name) / "repo"
        self.repo.mkdir()
        self.ctx = self.repo / "project-context"

    def cli(self, *args, ok=True):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = tc.main(["--repo", str(self.repo), *args])
        if ok:
            self.assertEqual(code, 0, err.getvalue() + out.getvalue())
            return json.loads(out.getvalue())
        self.assertNotEqual(code, 0, out.getvalue())
        return err.getvalue() + out.getvalue()

    def state(self):
        return json.loads((self.ctx / "state.json").read_text())

    def tmpfile(self, data):
        f = Path(self.tmp.name) / "in.json"
        f.write_text(json.dumps(data))
        return str(f)

    def init(self, workflow="new-feature", mode="autonomous", traits="backend", strategy="sequential", *extra):
        return self.cli("init", "--request", "test", "--workflow", workflow, "--mode", mode,
                        "--traits", traits, "--strategy", strategy, *extra)

    def fill(self, doc):
        f = self.ctx / doc
        text = f.read_text()
        if "Document status: pending" in text and doc != "ENGINEERING_REPORT.md":
            f.write_text(re.sub(r"\{\{.*?\}\}", "content", text).replace("status: pending", "status: ready"))

    def handoff(self, t, **kw):
        h = {"task_id": t["id"], "status": "completed", "summary": "done", "files_changed": [],
             "evidence": ["inspected"], "acceptance": [{"criterion": c, "met": True} for c in t["acceptance"]]}
        h.update(kw)
        return self.tmpfile(h)

    def finish(self, t):
        for r in tc.missing_approvals(self.state(), t["id"], t["risks"]):
            self.cli("approve", t["id"], r, "--evidence", "user said yes")
        self.cli("start", t["id"], "--execution", "inline")
        self.cli("submit", t["id"], "--handoff", self.handoff(t))
        self.cli("review", t["id"])

    def close(self, phase):
        for w in tc.schedule(self.state()["tasks"], "sequential"):
            t = next(x for x in self.state()["tasks"] if x["id"] == w["tasks"][0])
            if w["phase"] == phase and t["status"] != "done":
                self.finish(t)
        for d in tc.PHASE_INFO[phase]["docs"]:
            self.fill(d)
        if tc.PHASE_INFO[phase].get("requires_check"):
            self.cli("run-check", "ok", "--", sys.executable, "-c", "print('ok')")
        g = tc.POLICY["gate_approvals"].get(phase)
        if g:
            self.cli("approve", phase, g, "--evidence", "user said yes")
        if phase == "delivery":
            self.report()
        self.cli("gate", phase)

    def report(self):
        return self.cli("report", "--notes", self.tmpfile({"summary": "s", "how_to_run": "r", "limitations": []}))

    def advance(self, phase):
        while True:
            cur = self.cli("next")["phase"]
            if cur == phase:
                return
            self.close(cur)

    def task_in(self, phase, who=None):
        return next(t for t in self.state()["tasks"] if t["phase"] == phase and (who is None or t["specialist"] == who))


class ScenarioTests(Base):
    def test_scenarios(self):
        self.assertGreaterEqual(len(SCENARIOS), 9)
        for sc in SCENARIOS:
            with self.subTest(sc["name"]):
                r = tc.route(sc["request"])
                self.assertEqual((r["workflow"], r["mode"]), (sc["workflow"], sc["mode"]))
                self.assertEqual(set(r["trait_hints"]), set(sc["traits"]))
                chosen, excluded = tc.select(sc["workflow"], sc["traits"], sc["mode"])
                self.assertEqual(set(chosen), set(sc["specialists"]))
                self.assertEqual(set(chosen) | set(excluded), set(tc.POLICY["specialists"]))
                tasks = tc.draft_tasks(sc["workflow"], sc["mode"], sc["traits"], chosen)
                tc.validate_tasks(tasks, {"workflow": sc["workflow"], "mode": sc["mode"], "specialists": chosen})
                by_id = {t["id"]: t for t in tasks}
                for strategy in ("parallel", "sequential"):
                    waves = tc.schedule(tasks, strategy)
                    pos = {i: n for n, w in enumerate(waves) for i in w["tasks"]}
                    self.assertEqual(set(pos), set(by_id))
                    order = [tc.PHASES.index(w["phase"]) for w in waves]
                    self.assertEqual(order, sorted(order))
                    for t in tasks:
                        for d in t["depends_on"]:
                            self.assertLess(pos[d], pos[t["id"]])
                    for w in waves:
                        group = [by_id[i] for i in w["tasks"]]
                        if strategy == "sequential":
                            self.assertEqual(len(group), 1)
                        for i, a in enumerate(group):
                            for b in group[i + 1:]:
                                self.assertFalse(tc.overlap(a, b))
                waves = tc.schedule(tasks, "parallel")
                impl = {t["specialist"]: n for n, w in enumerate(waves) if w["phase"] == "implementation"
                        for t in (by_id[i] for i in w["tasks"])}
                for a, b in sc["parallel"]:
                    self.assertEqual(impl[a], impl[b])
                for a, b in sc["before"]:
                    self.assertLess(impl[a], impl[b])
                if sc["mode"] == "planning":
                    self.assertFalse(any(t["kind"] == "implement" for t in tasks))
                # every selected specialist gets work
                self.assertEqual({t["specialist"] for t in tasks} - {"orchestrator"}, set(chosen))

    def test_full_lifecycle(self):
        for name in ("multi-tenant-saas", "no-database", "bug-investigation", "architecture-review", "architecture-design", "refactoring"):
            sc = next(s for s in SCENARIOS if s["name"] == name)
            with self.subTest(name):
                self.repo = Path(self.tmp.name) / name
                self.repo.mkdir()
                self.ctx = self.repo / "project-context"
                self.init(sc["workflow"], sc["mode"], ",".join(sc["traits"]), "parallel")
                self.advance(None)
                for d in tc.POLICY["documents"]:
                    text = (self.ctx / d).read_text()
                    self.assertNotIn("Document status: pending", text)
                    self.assertNotIn("{{", text)
                db = (self.ctx / "DATABASE_SCHEMA.md").read_text()
                self.assertEqual("not-applicable" in db, "database" not in sc["traits"])


class EngineTests(Base):
    def test_unknown_and_missing_traits(self):
        self.assertIn("unknown traits", self.cli("select", "--workflow", "new-project", "--traits", "x", ok=False))
        self.assertIn("no implementation area", self.cli("select", "--workflow", "refactoring", ok=False))

    def test_override_needs_reason(self):
        self.cli("init", "--request", "r", "--workflow", "new-feature", "--traits", "backend", "--include", "technical-writer", ok=False)

    def test_plan_validation(self):
        self.init(traits="backend,frontend")
        tasks = self.state()["tasks"]
        b, f = self.task_in("implementation", "backend-engineer"), self.task_in("implementation", "frontend-engineer")

        def attempt(mut, msg):
            ts = json.loads(json.dumps(tasks))
            m = {t["id"]: t for t in ts}
            mut(m[b["id"]], m[f["id"]])
            self.assertIn(msg, self.cli("plan", "--file", self.tmpfile(ts), ok=False))

        attempt(lambda x, y: (x.update(depends_on=[y["id"]]), y.update(depends_on=[x["id"]])), "cycle")
        attempt(lambda x, y: x.update(specialist="ml-engineer"), "not selected")
        attempt(lambda x, y: x.update(owns=["../etc"]), "relative")
        attempt(lambda x, y: x.update(acceptance=[]), "acceptance")
        attempt(lambda x, y: x.update(depends_on=[tasks[-1]["id"]]), "later phase")

    def test_overlap_serialized(self):
        self.init(traits="backend,frontend", strategy="parallel")
        tasks = self.state()["tasks"]
        for t in tasks:
            if t["phase"] == "implementation":
                t["owns"] = ["src" if t["specialist"].startswith("b") else "src/ui"]
        waves = self.cli("plan", "--file", self.tmpfile(tasks))["waves"]
        self.assertTrue(all(len(w["tasks"]) == 1 for w in waves if w["phase"] == "implementation"))

    def test_execution_honesty(self):
        self.init()
        self.advance("implementation")
        t = self.task_in("implementation")
        self.cli("submit", t["id"], "--handoff", self.handoff(t), ok=False)
        self.cli("review", t["id"], ok=False)
        self.assertIn("--invocation", self.cli("start", t["id"], "--execution", "native-subagent", ok=False))
        self.cli("start", t["id"], "--execution", "inline")
        self.cli("submit", t["id"], "--handoff", self.handoff(t, evidence=[]), ok=False)
        self.cli("submit", t["id"], "--handoff", self.handoff(t, acceptance=[]), ok=False)
        self.cli("submit", t["id"], "--handoff", self.handoff(t, files_changed=["other/x.py"]), ok=False)
        self.cli("submit", t["id"], "--handoff", self.handoff(t, deviations=["moved file"]))
        self.cli("review", t["id"], ok=False)
        self.cli("review", t["id"], "--note", "accepted")
        self.assertFalse(self.report()["complete"])
        rep = (self.ctx / "ENGINEERING_REPORT.md").read_text()
        self.assertIn("INCOMPLETE", rep)
        self.assertIn("inline by orchestrator", rep)
        self.assertIn("not executed", rep)
        self.assertIn("No checks were run", rep)

    def test_sequential_and_parallel_limits(self):
        self.init(traits="backend,frontend")
        self.advance("implementation")
        a, b = self.cli("next")["ready"]
        self.cli("start", a, "--execution", "native-subagent", "--invocation", "agent-1")
        self.assertIn("concurrency", self.cli("start", b, "--execution", "native-subagent", "--invocation", "agent-2", ok=False))
        self.cli("plan", "--strategy", "parallel")
        self.cli("start", b, "--execution", "native-subagent", "--invocation", "agent-2")

    def test_approvals(self):
        self.init(mode="supervised", traits="backend,auth")
        self.close("discovery")
        for t in [t for t in self.state()["tasks"] if t["phase"] == "architecture"]:
            self.finish(t)
        for d in tc.PHASE_INFO["architecture"]["docs"]:
            self.fill(d)
        self.assertIn("major-architecture", self.cli("gate", "architecture", ok=False))
        self.close("architecture")
        self.close("planning")
        t = self.task_in("implementation")
        self.assertIn("sensitive", self.cli("start", t["id"], "--execution", "inline", ok=False))
        self.cli("approve", t["id"], "sensitive", "--evidence", "no", "--deny")
        self.cli("start", t["id"], "--execution", "inline", ok=False)
        for risk in tc.POLICY["approvals"]["mandatory"]:
            for mode in tc.POLICY["modes"]:
                self.assertEqual(tc.required_approvals(mode, [risk]), [risk])
        self.assertEqual(tc.required_approvals("autonomous", ["sensitive"]), [])

    def test_gates_and_checks(self):
        self.init()
        self.cli("gate", "qa", ok=False)
        self.cli("gate", "discovery", ok=False)
        self.finish(self.task_in("discovery"))
        f = self.ctx / "PRD.md"
        f.write_text(f.read_text().replace("status: pending", "status: ready"))
        self.assertIn("placeholders", self.cli("gate", "discovery", ok=False))
        f.write_text(tc.template("PRD.md"))
        self.advance("integration")
        self.finish(self.task_in("integration"))
        self.cli("record-check", "e2e", "--result", "not-run", "--evidence", "no browser")
        self.assertIn("no passing check", self.cli("gate", "integration", ok=False))
        self.cli("run-check", "build", "--", sys.executable, "-c", "raise SystemExit(3)", ok=False)
        self.assertEqual(self.state()["checks"][-1]["exit_code"], 3)
        self.assertIn("failed", self.cli("gate", "integration", ok=False))
        c = self.cli("run-check", "build", "--", sys.executable, "-c", "print(1)")
        (self.ctx / c["log"]).write_text("tampered")
        self.assertIn("altered", self.cli("gate", "integration", ok=False))

    def test_security_rework_and_decisions(self):
        self.init(traits="backend,auth")
        self.advance("security")
        d = self.ctx / "DECISIONS.md"
        orig = d.read_text()
        d.write_text(orig.replace("content", "rewritten"))
        self.assertIn("rewritten", self.cli("gate", "security", ok=False))
        d.write_text(orig + "\n### ADR-002\n")
        t = self.task_in("security")
        self.cli("start", t["id"], "--execution", "inline")
        self.cli("submit", t["id"], "--handoff", self.handoff(t, findings=[{"severity": "high", "description": "idor"}]))
        self.cli("review", t["id"])
        self.fill("SECURITY_REVIEW.md")
        self.assertIn("idor", self.cli("gate", "security", ok=False))
        self.cli("reopen", "implementation", "--note", "fix idor")
        self.assertEqual(tc.latest_checks(self.state()), [])
        self.advance(None)
        self.cli("init", "--request", "again", "--workflow", "debugging", "--traits", "backend", ok=False)
        self.init("debugging", "autonomous", "backend", "sequential", "--new-run")
        self.assertIn("ADR-002", d.read_text())
        self.assertTrue(list((self.ctx / "history").iterdir()))

    def test_budget_limits(self):
        self.init("new-feature", "autonomous", "backend", "parallel", "--budget", "economy")
        self.advance("implementation")
        t = self.task_in("implementation")
        start = ("start", t["id"], "--execution", "native-subagent", "--invocation", "a1")
        self.assertIn("budget", self.cli(*start, ok=False))
        self.cli("extend-budget", "--subagents", "1", "--evidence", "user agreed")
        self.cli(*start)
        self.cli("reset", t["id"], "--note", "x")
        self.assertIn("budget", self.cli(*start, ok=False))
        self.cli("reopen", "implementation", "--note", "fix")
        self.assertIn("rework budget", self.cli("reopen", "implementation", "--note", "again", ok=False))
        self.cli("extend-budget", "--rework", "1", "--evidence", "user agreed")
        self.cli("reopen", "implementation", "--note", "again")

    def test_bugbot_routing(self):
        self.assertEqual(tc.route("Run bugbot on my branch changes")["workflow"], "code-review")

    def test_bug_review_gate(self):
        self.init()
        self.advance("bugbot")
        t = self.task_in("bugbot", "bugbot")
        self.cli("start", t["id"], "--execution", "native-subagent", "--invocation", "rev-1")
        self.cli("submit", t["id"], "--handoff", self.handoff(t, findings=[{"severity": "high", "description": "off by one"}]))
        self.cli("review", t["id"])
        self.fill("BUG_REVIEW.md")
        self.assertIn("off by one", self.cli("gate", "bugbot", ok=False))
        self.cli("reopen", "implementation", "--note", "fix")
        self.advance("security")

    def test_planning_mode_blocks_code(self):
        self.init(mode="planning")
        tasks = self.state()["tasks"]
        tasks[0]["owns"] = ["src"]
        self.assertIn("outside project-context", self.cli("plan", "--file", self.tmpfile(tasks), ok=False))

    def test_report_uses_git_and_detects_edits(self):
        g = lambda *a: subprocess.run(["git", "-C", str(self.repo), "-c", "user.email=a@b", "-c", "user.name=a", *a], check=True, capture_output=True)
        g("init")
        (self.repo / "a.txt").write_text("1")
        g("add", ".")
        g("commit", "-m", "i")
        self.init(mode="planning")
        (self.repo / "a.txt").write_text("2")
        (self.repo / "b.txt").write_text("1")
        self.advance("delivery")
        self.report()
        f = self.ctx / "ENGINEERING_REPORT.md"
        self.assertIn("modified: `a.txt`", f.read_text())
        self.assertIn("created: `b.txt`", f.read_text())
        f.write_text(f.read_text() + "x")
        self.assertIn("edited afterwards", self.cli("gate", "delivery", ok=False))


if __name__ == "__main__":
    unittest.main()
