import contextlib
import io
import json
import re
import sys
import tempfile
import zipfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
sys.dont_write_bytecode = True
import install  # noqa: E402
import package  # noqa: E402
import teamctl as tc  # noqa: E402

P = tc.POLICY
SECTIONS = ["Responsibilities", "Inputs", "Execution", "Deliverables", "Quality criteria", "Constraints", "Handoff"]
SKILLS = [ROOT / "SKILL.md"] + sorted((ROOT / "skills").glob("*/SKILL.md"))


def frontmatter(path):
    m = re.match(r"^---\n(.*?)\n---\n(.*)$", path.read_text(encoding="utf-8"), re.S)
    assert m, f"{path}: no frontmatter"
    data, cur = {}, None
    for line in m.group(1).splitlines():
        if line.startswith("#"):
            continue
        k, v = line.strip().split(":", 1)
        v = v.strip()
        if line.startswith("  "):
            data[cur][k] = json.loads(v) if v.startswith('"') else v
        elif v == "":
            data[k], cur = {}, k
        else:
            assert v.startswith('"') or ": " not in v, f"{path}: unquoted colon in {k}"
            data[k] = json.loads(v) if v.startswith('"') else v
    return data, m.group(2)


def section(body, name):
    return body.split(f"## {name}\n", 1)[1].split("\n## ", 1)[0]


class SkillTests(unittest.TestCase):
    def test_spec_compliance(self):
        for f in SKILLS:
            meta, body = frontmatter(f)
            with self.subTest(f.parent.name):
                self.assertLessEqual(set(meta), {"name", "description", "license", "compatibility", "metadata", "allowed-tools"})
                self.assertRegex(meta["name"], r"^[a-z0-9]+(-[a-z0-9]+)*$")
                self.assertLessEqual(len(meta["name"]), 64)
                self.assertEqual(meta["name"], P["skill_name"] if f.parent == ROOT else f.parent.name)
                self.assertTrue(0 < len(meta["description"]) <= 1024)
                self.assertRegex(meta["description"], r"\bUsed? when\b")
                self.assertLessEqual(len(meta.get("compatibility", "")), 500)
                self.assertTrue(all(isinstance(v, str) for v in meta["metadata"].values()))
                self.assertLess(len(body.splitlines()), 500)
                self.assertNotRegex(body, r"\$\d|\$ARGUMENTS")
                for s in SECTIONS:
                    self.assertIn(f"\n## {s}\n", body)

    def test_team_appears_without_being_asked(self):
        t3 = (ROOT / "rules" / "t3-team.md").read_text()
        self.assertIn("whenever this skill runs", t3)
        self.assertIn("Create a thread only for a selected specialist", t3)
        visible = (ROOT / "rules" / "visible-team.md").read_text()
        self.assertIn("without waiting to be asked", visible)
        self.assertIn("rules/visible-team.md", (ROOT / "SKILL.md").read_text())

    def test_default_path_needs_no_python(self):
        main = (ROOT / "SKILL.md").read_text()
        self.assertNotRegex(main, r"teamctl|scripts/|Python")
        self.assertIn("rules/orchestration.md", main)

    def test_links_resolve_inside_bundle(self):
        files = [ROOT / "SKILL.md"] + [f for d in ("skills", "rules", "workflows", "adapters") for f in (ROOT / d).rglob("*.md")]
        for f in files:
            for link in re.findall(r"\]\(([^)#]+)\)", f.read_text(encoding="utf-8")):
                if link.startswith("http"):
                    continue
                target = (f.parent / link).resolve()
                self.assertTrue(target.exists(), f"{f}: broken link {link}")
                self.assertIn(target.relative_to(ROOT).parts[0], install.BUNDLE, f"{f}: {link} is not installed")

    def test_policy_matches_files(self):
        self.assertEqual(set(P["specialists"]), {f.parent.name for f in SKILLS[1:]})
        self.assertEqual(set(P["workflows"]), {f.stem for f in (ROOT / "workflows").glob("*.md")})
        self.assertEqual({r["workflow"] for r in P["routing"]}, set(P["workflows"]))
        for w in P["workflows"].values():
            self.assertLessEqual(set(w["selection"]), set(P["specialists"]))
            for r in w["selection"].values():
                if r != "always":
                    self.assertLessEqual(set(r), set(P["traits"]))
        for t in P["documents"].values():
            self.assertIn("Document status: pending", (ROOT / "templates" / t).read_text())
        self.assertEqual((ROOT / "rules" / "orchestration-policy.md").read_text(), tc.render_reference())
        proto = (ROOT / "rules" / "team-protocol.md").read_text()
        for risk in [*P["approvals"]["mandatory"], "sensitive"]:
            self.assertIn(f"`{risk}`", proto)
        for k in json.loads((ROOT / "templates" / "handoff.json").read_text()):
            if k != "task_id":
                self.assertIn(f"`{k}`", proto)

    def test_no_contradictory_instructions(self):
        owners = {}
        main = (ROOT / "SKILL.md").read_text()
        seen = {}
        for sid, spec in P["specialists"].items():
            meta, body = frontmatter(ROOT / "skills" / sid / "SKILL.md")
            self.assertIn(f"skills/{sid}/SKILL.md", main)
            self.assertIn("../../rules/team-protocol.md", body)
            for r in spec["rules"]:
                self.assertIn(f"../../rules/{r}.md", body)
            kinds = P["kind_permissions"][spec["kind"]]
            self.assertIn("Task kinds for this role: " + ", ".join(kinds) + ".", body)
            for d in spec["owns_docs"]:
                self.assertNotIn(d, owners, f"{d} has two owners")
                owners[d] = sid
            claimed = set(re.findall(r"\b([A-Z_]+\.md)\b", section(body, "Deliverables")))
            self.assertEqual(claimed, set(spec["owns_docs"]), sid)
            if "implement" not in kinds:
                self.assertRegex(section(body, "Constraints"), r"Do not (write production code|patch code|change source code|choose technologies)")
            for line in body.splitlines():
                if re.match(r"^(- |\d+\. )", line) and "assignment from the orchestrator" not in line:
                    text = re.sub(r"^(- |\d+\. )", "", line)
                    self.assertFalse(text in seen, f"duplicated in {sid}: {text}")
                    seen[text] = sid


class AdapterTests(unittest.TestCase):
    def run_install(self, *args):
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            return install.main(list(args))

    def test_generated_adapters(self):
        allowed = {"claude-code": {"name", "description", "model", "disallowedTools"},
                   "cursor": {"name", "description", "model"}, "opencode": {"description", "mode"}}
        for h, loc in install.HARNESSES.items():
            if not loc[2]:
                continue
            d = ROOT / "adapters" / h / "agents"
            files = install.adapters(h)
            self.assertEqual({f.name: f.read_text() for f in d.iterdir()}, files)
            for f in d.iterdir():
                if h == "codex":
                    if sys.version_info >= (3, 11):
                        import tomllib
                        self.assertEqual(set(tomllib.loads(f.read_text())), {"name", "description", "developer_instructions"})
                else:
                    self.assertEqual(set(frontmatter(f)[0]), allowed[h])

    def test_install_cycle(self):
        with tempfile.TemporaryDirectory() as t:
            for h in install.HARNESSES:
                self.assertEqual(self.run_install("install", "--harness", h, "--target", t), 0)
                self.assertEqual(self.run_install("install", "--harness", h, "--target", t), 0)
                skill, agents = install.locations(h, "project", t)
                self.assertTrue((skill / "scripts" / "teamctl.py").exists())
                self.assertEqual(self.run_install("uninstall", "--harness", h, "--target", t), 0)
                self.assertFalse(skill.exists())
                if agents:
                    self.assertEqual(list(agents.iterdir()), [])
            skill, _ = install.locations("cursor", "project", t)
            skill.mkdir(parents=True)
            self.assertEqual(self.run_install("install", "--harness", "cursor", "--target", t), 1)
            self.run_install("uninstall", "--harness", "cursor", "--target", t)
            self.assertTrue(skill.exists())


class SampleTests(unittest.TestCase):
    def test_sample_is_consistent(self):
        run = tc.Run(ROOT / "examples" / "sample-project").load()
        self.assertIsNone(run.current())
        tc.validate_tasks(run.s["tasks"], run.s)
        for d in P["documents"]:
            self.assertEqual(tc.doc_problems(run, d), [])
        for t in run.s["tasks"]:
            tc.validate_handoff(t, t["handoff"])
        import hashlib
        for c in run.s["checks"]:
            self.assertEqual(hashlib.sha256((run.dir / c["log"]).read_bytes()).hexdigest(), c["sha256"])


class PackageTests(unittest.TestCase):
    def test_zip_is_current_and_installable(self):
        with zipfile.ZipFile(package.OUTPUT) as z, tempfile.TemporaryDirectory() as t:
            self.assertTrue({n: z.read(n) for n in z.namelist()} == package.contents(),
                            "ZIP is stale; run python3 scripts/package.py")
            z.extractall(t)
            self.assertTrue((Path(t) / install.NAME / "INSTALL.md").exists())
            script = Path(t) / install.NAME / "scripts" / "install.py"
            import subprocess
            subprocess.run([sys.executable, str(script), "install", "--harness", "codex", "--target", t],
                           check=True, capture_output=True)
            self.assertTrue((Path(t) / ".agents" / "skills" / install.NAME / "SKILL.md").exists())
