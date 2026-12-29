#!/usr/bin/env python3
"""Control plane for the AI Engineering Team.

Deterministic routing, specialist selection, scheduling, approvals, evidence
capture and phase gates. Standard library only (Python 3.9+).
"""
import argparse
import datetime
import hashlib
import json
import os
import posixpath
import re
import shutil
import subprocess
import sys
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
POLICY = json.loads((ROOT / "core" / "policy.json").read_text(encoding="utf-8"))
ORCH = POLICY["orchestrator"]
PHASES = [p["id"] for p in POLICY["phases"]]
PHASE_INFO = {p["id"]: p for p in POLICY["phases"]}
STATUS_RE = re.compile(r"^Document status: (pending|ready|not-applicable)(?: - (.*))?$", re.M)
PLACEHOLDER_RE = re.compile(r"\{\{[^}\n]+\}\}")


class TeamError(Exception):
    pass


def now():
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def matches(patterns, text):
    return any(re.search(p, text) for p in patterns)


# ---------------------------------------------------------------- routing

def route(request):
    text = " ".join(request.lower().split())
    workflow = next((r["workflow"] for r in POLICY["routing"] if matches(r["patterns"], text)), None)
    mode = POLICY["default_mode"]
    if workflow != "code-review" and matches(POLICY["planning_patterns"], text):
        mode = "planning"
    traits = [t for t, pats in POLICY["trait_hints"].items()
              if matches(pats, text) and not matches(POLICY["trait_exclusions"].get(t, []), text)]
    return {"workflow": workflow, "mode": mode, "trait_hints": traits}


# -------------------------------------------------------------- selection

def check_inputs(workflow, mode, traits):
    if workflow not in POLICY["workflows"]:
        raise TeamError(f"unknown workflow '{workflow}'. Choose one of: {', '.join(POLICY['workflows'])}")
    if mode not in POLICY["modes"]:
        raise TeamError(f"unknown mode '{mode}'. Choose one of: {', '.join(POLICY['modes'])}")
    unknown = sorted(set(traits) - set(POLICY["traits"]))
    if unknown:
        raise TeamError(f"unknown traits: {', '.join(unknown)}. Known: {', '.join(POLICY['traits'])}")


def select(workflow, traits, mode=None):
    wf = POLICY["workflows"][workflow]
    chosen, excluded = {}, {}
    for sid in POLICY["specialists"]:
        rule = wf["selection"].get(sid, [])
        if rule == "always":
            chosen[sid] = f"required by the {workflow} workflow"
            continue
        hit = [t for t in rule if t in traits]
        if hit:
            chosen[sid] = "traits: " + ", ".join(hit)
        elif rule:
            excluded[sid] = "none of these traits apply: " + ", ".join(rule)
        else:
            excluded[sid] = f"not used by the {workflow} workflow"
    if wf["needs_implementer"] and not implementers(chosen):
        raise TeamError("no implementation area identified. Inspect the repository and pass at least one of: "
                        "backend, frontend, database, ml, deployment")
    if mode == "planning":
        used = {t["specialist"] for t in draft_tasks(workflow, mode, traits, chosen)}
        for sid in [x for x in chosen if x not in used]:
            del chosen[sid]
            excluded[sid] = "would be needed for implementation; no task in planning mode"
    return chosen, excluded


def implementers(chosen):
    return [s for s in chosen if POLICY["specialists"][s]["kind"] == "implement"]


def active_phases(workflow, mode):
    return [p for p in PHASES if p in POLICY["workflows"][workflow]["phases"] and p in POLICY["modes"][mode]["phases"]]


def doc_applies(doc, traits):
    need = POLICY["conditional_docs"].get(doc)
    return need is None or any(t in traits for t in need)


# --------------------------------------------------------------- planning

def ctx(doc):
    return f"project-context/{doc}"


def draft_tasks(workflow, mode, traits, chosen):
    phases = active_phases(workflow, mode)
    tasks = []

    def add(phase, who, kind, title, owns, acceptance, deps=(), risks=()):
        if phase not in phases:
            return None
        tid = f"T{len(tasks) + 1:02d}"
        tasks.append({"id": tid, "title": title, "phase": phase, "specialist": who, "kind": kind,
                      "depends_on": [d for d in deps if d], "owns": list(owns),
                      "acceptance": list(acceptance), "risks": list(risks)})
        return tid

    def pick(sid):
        return sid if sid in chosen else ORCH

    review = workflow == "code-review"
    add("discovery", pick("product-engineer"), "design",
        {"debugging": "Record the observed failure and expected behavior",
         "code-review": "Record review scope and evaluation criteria"}.get(workflow, "Define requirements and acceptance criteria"),
        [ctx("PRD.md")], ["Scope, assumptions and testable acceptance criteria are recorded in PRD.md"])

    arch = pick("software-architect")
    arch_docs = [ctx("ARCHITECTURE.md"), ctx("DECISIONS.md")]
    if doc_applies("API_CONTRACTS.md", traits):
        arch_docs.append(ctx("API_CONTRACTS.md"))
    a = add("architecture", arch, "design", "Define architecture, contracts and decisions", arch_docs,
            ["Each significant decision cites the requirement that justifies it"])
    if "database-architect" in chosen:
        add("architecture", "database-architect", "design", "Design the data model", [ctx("DATABASE_SCHEMA.md")],
            ["Entities, constraints, indexes and migration approach are defined"], [a])
    if "ml-engineer" in chosen:
        add("architecture", "ml-engineer", "design", "Design the ML approach and evaluation protocol", [],
            ["Data sources, split strategy, baseline and success metric are defined"], [a])
    if "security-engineer" in chosen:
        add("architecture", "security-engineer", "review", "Produce a threat model for the design", [],
            ["Trust boundaries, threats and required mitigations are listed"], [a])

    add("planning", ORCH, "design", "Break the work into tasks with owners and dependencies",
        [ctx("IMPLEMENTATION_PLAN.md")], ["Every task has one owner, dependencies, owned paths and acceptance criteria"])

    impl = implementers(chosen)
    pre = []
    if workflow == "refactoring":
        pre.append(add("implementation", "qa-engineer", "implement", "Capture current behavior with characterization tests",
                       ["tests/characterization"], ["Characterization tests pass against the unchanged code"]))
    built = []
    for sid in impl:
        if sid == "devops-engineer" and len(impl) > 1:
            continue
        risks = ["sensitive"] if sid == "backend-engineer" and "auth" in traits else []
        area = sid.split("-")[0]
        built.append(add("implementation", sid, "implement", f"Implement the {area} work", [area],
                         [f"The {area} work meets its assigned acceptance criteria"], pre, risks))
    if "devops-engineer" in impl and len(impl) > 1:
        add("implementation", "devops-engineer", "implement", "Implement build, deployment and observability setup",
            ["infra"], ["Build and deployment configuration works in a local or test setting"], built or pre)

    add("integration", ORCH, "verify", "Integrate modules and verify contracts", ["."],
        ["Integrated code builds and honors the shared contracts"])

    if review:
        for sid in chosen:
            if sid not in ("security-engineer", "bugbot"):
                add("qa", sid, "review", f"Review from the {POLICY['specialists'][sid]['title']} perspective", [],
                    ["Findings cite evidence and severity"])
    else:
        add("qa", pick("qa-engineer"), "verify", "Run verification and validate acceptance criteria",
            [ctx("TEST_REPORT.md"), "tests"], ["Every acceptance criterion has a recorded result"])

    add("bugbot", pick("bugbot"), "review", "Review the changes for bugs and regressions",
        [ctx("BUG_REVIEW.md")], ["The changes were reviewed and confirmed bugs are recorded"])

    add("security", pick("security-engineer"), "review",
        "Perform the security review" if "security-engineer" in chosen else "Perform the baseline security check",
        [ctx("SECURITY_REVIEW.md")], ["Findings are recorded with severity and evidence"])

    if "technical-writer" in chosen and not review and mode != "planning":
        add("delivery", "technical-writer", "docs", "Write project documentation", ["docs", "README.md"],
            ["Setup instructions were followed successfully from a clean state"])
    return tasks


def norm(path):
    p = posixpath.normpath(path.replace("\\", "/").strip())
    if p in ("*", "**", "./**"):
        return "."
    if p.endswith("/**"):
        p = p[:-3]
    if p.startswith("/") or p == ".." or p.startswith("../") or re.match(r"^[A-Za-z]:", p):
        raise TeamError(f"owned path must be relative to the repository: {path}")
    return p


def covers(owner, path):
    o, p = norm(owner), norm(path)
    return o == "." or o == p or p.startswith(o + "/")


def overlap(a, b):
    return any(covers(x, y) or covers(y, x) for x in a["owns"] for y in b["owns"])


def validate_tasks(tasks, state):
    errors = []
    ids = [t.get("id") for t in tasks]
    if len(ids) != len(set(ids)):
        errors.append("duplicate task ids")
    by_id = {t.get("id"): t for t in tasks}
    active = active_phases(state["workflow"], state["mode"])
    known_risks = set(POLICY["approvals"]["mandatory"]) | {"sensitive"}
    for t in tasks:
        tid = t.get("id")
        missing = [k for k in ("id", "title", "phase", "specialist", "kind", "depends_on", "owns", "acceptance") if k not in t]
        if missing:
            errors.append(f"{tid}: missing fields {', '.join(missing)}")
            continue
        t.setdefault("risks", [])
        who, kind, phase = t["specialist"], t["kind"], t["phase"]
        if phase not in active:
            errors.append(f"{tid}: phase '{phase}' is not active in this run")
            continue
        if kind not in POLICY["phase_kinds"][phase]:
            errors.append(f"{tid}: kind '{kind}' is not allowed in phase '{phase}'")
        if who != ORCH:
            if who not in state["specialists"]:
                errors.append(f"{tid}: specialist '{who}' is not selected for this run")
            elif kind not in POLICY["kind_permissions"][POLICY["specialists"][who]["kind"]]:
                errors.append(f"{tid}: '{who}' cannot take a '{kind}' task")
        if not t["acceptance"]:
            errors.append(f"{tid}: no acceptance criteria")
        if kind in ("implement", "docs") and not t["owns"]:
            errors.append(f"{tid}: a '{kind}' task must declare owned paths")
        for r in t["risks"]:
            if r not in known_risks:
                errors.append(f"{tid}: unknown risk '{r}'")
        for path in t["owns"]:
            try:
                inside = covers("project-context", path)
            except TeamError as e:
                errors.append(f"{tid}: {e}")
                continue
            if not inside and (state["mode"] == "planning" or not POLICY["workflows"][state["workflow"]]["writes_code"]):
                errors.append(f"{tid}: '{path}' is outside project-context, which this run may not modify")
            if covers(path, ctx("state.json")) and norm(path) != ".":
                errors.append(f"{tid}: the ledger cannot be owned by a task")
        for d in t["depends_on"]:
            if d not in by_id:
                errors.append(f"{tid}: unknown dependency '{d}'")
            elif by_id[d].get("phase") in PHASES and PHASES.index(by_id[d]["phase"]) > PHASES.index(phase):
                errors.append(f"{tid}: depends on '{d}' in a later phase")
    if not errors:
        seen, stack = set(), set()

        def visit(i):
            if i in stack:
                raise TeamError(f"dependency cycle through '{i}'")
            if i in seen:
                return
            stack.add(i)
            for d in by_id[i]["depends_on"]:
                visit(d)
            stack.discard(i)
            seen.add(i)
        try:
            for i in ids:
                visit(i)
        except TeamError as e:
            errors.append(str(e))
    if errors:
        raise TeamError("invalid plan:\n- " + "\n- ".join(errors))


def schedule(tasks, strategy, cap=None):
    """Return execution waves. Tasks sharing a wave are independent and disjoint."""
    limit = (cap or POLICY["max_parallel"]) if strategy == "parallel" else 1
    done, waves = set(), []
    for phase in PHASES:
        todo = [t for t in tasks if t["phase"] == phase]
        while todo:
            wave = []
            for t in todo:
                if len(wave) < limit and all(d in done for d in t["depends_on"]) and not any(overlap(t, w) for w in wave):
                    wave.append(t)
            if not wave:
                raise TeamError("plan cannot be scheduled")
            waves.append({"phase": phase, "tasks": [t["id"] for t in wave]})
            done.update(t["id"] for t in wave)
            todo = [t for t in todo if t["id"] not in done]
    return waves


def budget(state):
    """Limits for a run. Runs created before budgets existed keep the full limits."""
    b = dict(POLICY["budgets"][state.get("budget", "full")])
    b["max_subagents"] += state.get("extra_subagents", 0)
    b["max_rework"] += state.get("extra_rework", 0)
    return b


def waves_for(state):
    return schedule(state["tasks"], state["strategy"], budget(state)["max_parallel"])


# ------------------------------------------------------------------ state

class Run:
    def __init__(self, repo):
        self.repo = Path(repo).resolve()
        self.dir = self.repo / "project-context"
        self.file = self.dir / "state.json"
        self.s = None

    def load(self):
        if not self.file.exists():
            raise TeamError(f"no run found at {self.file}. Run 'init' first.")
        self.s = json.loads(self.file.read_text(encoding="utf-8"))
        return self

    def save(self):
        tmp = self.file.with_suffix(".tmp")
        tmp.write_text(json.dumps(self.s, indent=2) + "\n", encoding="utf-8")
        os.replace(tmp, self.file)
        self.write_status()

    def log(self, msg):
        self.s["events"].append({"at": now(), "event": msg})

    def task(self, tid):
        for t in self.s["tasks"]:
            if t["id"] == tid:
                return t
        raise TeamError(f"unknown task '{tid}'")

    def current(self):
        return next((p for p in PHASES if self.s["phases"][p]["status"] == "pending"), None)

    def write_status(self):
        s = self.s
        out = ["# Project status", "", "Document status: ready", "",
               f"- Run: {s['run_id']}", f"- Request: {s['request']}", f"- Workflow: {s['workflow']}",
               f"- Mode: {s['mode']}",
               f"- Budget: {s.get('budget', 'full')} ({s.get('subagents_used', 0)}/{budget(s)['max_subagents']} subagents, {s.get('rework_used', 0)}/{budget(s)['max_rework']} rework rounds)", f"- Execution strategy: {s['strategy']}",
               f"- Current phase: {self.current() or 'complete'}", f"- Updated: {now()}", "",
               "## Phases", "", "| Phase | Status | Note |", "| --- | --- | --- |"]
        out += [f"| {p} | {v['status']} | {v.get('note', '')} |" for p, v in s["phases"].items()]
        out += ["", "## Team", ""] + [f"- {k}: {v}" for k, v in s["specialists"].items()]
        out += ["", "## Tasks", "", "| Task | Phase | Owner | Status | Execution |", "| --- | --- | --- | --- | --- |"]
        out += [f"| {t['id']} {t['title']} | {t['phase']} | {t['specialist']} | {t['status']} | {exec_label(t)} |" for t in s["tasks"]]
        out += ["", "## Checks", ""] + ([f"- {c['name']}: {c['result']} ({c.get('command', 'manual')})" for c in latest_checks(s)] or ["None recorded."])
        out += ["", "## Blockers", ""]
        blockers = [f"- {t['id']}: {b}" for t in s["tasks"] if t["status"] in ("blocked", "failed")
                    for b in (t.get("handoff", {}).get("blockers") or [t.get("note", t["status"])])]
        out += blockers or ["None recorded."]
        out += ["", "## Approvals", ""]
        out += [f"- {a['scope']} / {a['risk']}: {a['decision']} ({a['evidence']})" for a in s["approvals"]] or ["None recorded."]
        (self.dir / "PROJECT_STATUS.md").write_text("\n".join(out) + "\n", encoding="utf-8")


def exec_label(t):
    e = t.get("execution")
    if not e:
        return "not executed"
    if e["kind"] == "native-subagent":
        return f"native subagent ({e['invocation']})"
    return "inline by orchestrator"


def git(repo, *args):
    try:
        r = subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True)
    except OSError:
        return None
    return r.stdout if r.returncode == 0 else None


def template(doc):
    return (ROOT / "templates" / POLICY["documents"][doc]).read_text(encoding="utf-8")


def not_applicable(doc, reason):
    title = template(doc).splitlines()[0]
    return f"{title}\n\nDocument status: not-applicable - {reason}\n"


def cmd_init(run, a):
    traits = split(a.traits)
    check_inputs(a.workflow, a.mode, traits)
    chosen, excluded = select(a.workflow, traits, a.mode)
    for sid in split(a.include):
        if sid not in POLICY["specialists"]:
            raise TeamError(f"unknown specialist '{sid}'")
        if not a.reason:
            raise TeamError("--include and --exclude require --reason")
        chosen[sid] = f"added by orchestrator: {a.reason}"
        excluded.pop(sid, None)
    for sid in split(a.exclude):
        if sid not in chosen:
            raise TeamError(f"'{sid}' is not selected")
        if not a.reason:
            raise TeamError("--include and --exclude require --reason")
        del chosen[sid]
        excluded[sid] = f"removed by orchestrator: {a.reason}"

    if run.file.exists():
        old = json.loads(run.file.read_text(encoding="utf-8"))
        if not a.new_run:
            raise TeamError("a run already exists. Continue it, or pass --new-run to archive it and start another.")
        arch = run.dir / "history" / old["run_id"]
        arch.mkdir(parents=True, exist_ok=True)
        for name in ["state.json", *POLICY["run_scoped_docs"]]:
            if (run.dir / name).exists():
                shutil.move(str(run.dir / name), str(arch / name))
        if (run.dir / "logs").exists():
            shutil.move(str(run.dir / "logs"), str(arch / "logs"))
    run.dir.mkdir(parents=True, exist_ok=True)

    active = active_phases(a.workflow, a.mode)
    phases = {}
    for p in PHASES:
        if p in active:
            phases[p] = {"status": "pending"}
        else:
            why = f"not part of {a.mode} mode" if p not in POLICY["modes"][a.mode]["phases"] else f"not part of the {a.workflow} workflow"
            phases[p] = {"status": "skipped", "note": why}
    for p in PHASES:
        for doc in PHASE_INFO[p]["docs"]:
            f = run.dir / doc
            if f.exists():
                prev = STATUS_RE.search(f.read_text(encoding="utf-8"))
                if not (prev and prev.group(1) == "not-applicable" and p in active and doc_applies(doc, traits)):
                    continue
            if p not in active:
                f.write_text(not_applicable(doc, phases[p]["note"]), encoding="utf-8")
            elif not doc_applies(doc, traits):
                f.write_text(not_applicable(doc, "none of these traits apply: " + ", ".join(POLICY["conditional_docs"][doc])), encoding="utf-8")
            else:
                f.write_text(template(doc), encoding="utf-8")

    tasks = draft_tasks(a.workflow, a.mode, traits, chosen)
    for t in tasks:
        t.update(status="pending", attempts=0)
    head = git(run.repo, "rev-parse", "HEAD")
    run.s = {"version": POLICY["version"], "run_id": datetime.datetime.now().strftime("%Y%m%d-%H%M%S-") + uuid.uuid4().hex[:4],
             "request": a.request, "workflow": a.workflow, "mode": a.mode, "strategy": a.strategy,
             "budget": a.budget, "subagents_used": 0, "rework_used": 0,
             "traits": traits, "specialists": chosen, "excluded": excluded, "phases": phases, "tasks": tasks,
             "approvals": [], "checks": [], "decisions_snapshot": "", "events": [],
             "baseline": head.strip() if head else None}
    validate_tasks(tasks, run.s)
    if "Document status: ready" in (run.dir / "DECISIONS.md").read_text(encoding="utf-8"):
        run.s["decisions_snapshot"] = decisions_body(run)
    run.log("run initialized")
    run.save()
    return {"run_id": run.s["run_id"], "specialists": chosen, "excluded": excluded, "phases": phases,
            "budget": a.budget, "waves": waves_for(run.s)}


def split(v):
    return [x.strip() for x in (v or "").split(",") if x.strip()]


def cmd_plan(run, a):
    if a.file:
        new = json.loads(Path(a.file).read_text(encoding="utf-8"))
        if isinstance(new, dict):
            new = new.get("tasks")
        if not isinstance(new, list) or not all(isinstance(t, dict) for t in new):
            raise TeamError("plan file must contain a list of tasks")
        old = {t["id"]: t for t in run.s["tasks"]}
        merged = []
        for t in new:
            prev = old.get(t.get("id"))
            if prev and prev["status"] != "pending":
                keys = ("phase", "specialist", "kind", "depends_on", "owns", "acceptance", "risks")
                if any(prev.get(k, []) != t.get(k, []) for k in keys):
                    raise TeamError(f"{t['id']} has already started and cannot be redefined")
                merged.append(prev)
                continue
            if t.get("phase") in run.s["phases"] and run.s["phases"][t["phase"]]["status"] == "passed":
                raise TeamError(f"{t.get('id')}: phase '{t['phase']}' is already closed; reopen it first")
            t = {k: v for k, v in t.items() if k in ("id", "title", "phase", "specialist", "kind", "depends_on", "owns", "acceptance", "risks")}
            t.update(status="pending", attempts=0)
            merged.append(t)
        kept = {t.get("id") for t in merged}
        dropped = [i for i, t in old.items() if i not in kept and t["status"] != "pending"]
        if dropped:
            raise TeamError(f"cannot drop started tasks: {', '.join(dropped)}")
        validate_tasks(merged, run.s)
        run.s["tasks"] = merged
        run.log("plan updated")
    if a.strategy:
        run.s["strategy"] = a.strategy
        run.log(f"strategy set to {a.strategy}")
    run.save()
    return {"strategy": run.s["strategy"], "waves": waves_for(run.s), "tasks": run.s["tasks"]}


# -------------------------------------------------------------- approvals

def required_approvals(mode, risks):
    return [r for r in risks if r in POLICY["approvals"]["mandatory"] or r in POLICY["modes"][mode]["extra_approvals"]]


def missing_approvals(state, scope, risks):
    out = []
    for r in required_approvals(state["mode"], risks):
        recs = [x for x in state["approvals"] if x["scope"] == scope and x["risk"] == r]
        if not recs or recs[-1]["decision"] != "approved":
            out.append(r)
    return out


def cmd_approve(run, a):
    allr = {**POLICY["approvals"]["mandatory"], **POLICY["approvals"]["supervised"]}
    if a.risk not in allr:
        raise TeamError(f"unknown risk '{a.risk}'. Known: {', '.join(allr)}")
    if a.scope not in PHASES:
        run.task(a.scope)
    if not a.evidence.strip():
        raise TeamError("evidence of the user's decision is required")
    rec = {"scope": a.scope, "risk": a.risk, "decision": "denied" if a.deny else "approved", "evidence": a.evidence, "at": now()}
    run.s["approvals"].append(rec)
    run.log(f"{rec['decision']}: {a.scope}/{a.risk}")
    run.save()
    return rec


# -------------------------------------------------------------- execution

def start_blockers(run, t):
    out = []
    if t["status"] not in ("pending", "blocked", "failed"):
        return [f"task is {t['status']}"]
    if t["attempts"] >= POLICY["max_attempts"]:
        out.append(f"attempt limit ({POLICY['max_attempts']}) reached; escalate to the user")
    if t["phase"] != run.current():
        out.append(f"current phase is '{run.current()}', task is in '{t['phase']}'")
    out += [f"waiting for {d}" for d in t["depends_on"] if run.task(d)["status"] != "done"]
    out += [f"needs human approval for '{r}'" for r in missing_approvals(run.s, t["id"], t.get("risks", []))]
    latest = {x["risk"]: x["decision"] for x in run.s["approvals"] if x["scope"] == t["id"]}
    out += [f"the user denied '{r}'" for r, d in latest.items() if d == "denied" and r not in t.get("risks", [])]
    running = [x for x in run.s["tasks"] if x["status"] == "running"]
    limit = budget(run.s)["max_parallel"] if run.s["strategy"] == "parallel" else 1
    if len(running) >= limit:
        out.append(f"concurrency limit {limit} reached")
    out += [f"owned paths overlap running task {x['id']}" for x in running if overlap(t, x)]
    return out


def assignment(run, t):
    who = t["specialist"]
    spec = POLICY["specialists"].get(who)
    reads = spec["reads"] if spec else list(POLICY["documents"])
    rules = ["team-protocol"] + (spec["rules"] if spec else [])
    return {"task_id": t["id"], "title": t["title"], "specialist": who, "kind": t["kind"], "phase": t["phase"],
            "mode": run.s["mode"], "workflow": run.s["workflow"], "repository": str(run.repo),
            "agent_name": POLICY["agent_prefix"] + who if spec else None,
            "skill": str(ROOT / "skills" / who / "SKILL.md") if spec else str(ROOT / "SKILL.md"),
            "rules": [str(ROOT / "rules" / f"{r}.md") for r in rules],
            "read_first": [ctx(d) for d in reads],
            "templates": {d: str(ROOT / "templates" / f) for d, f in POLICY["documents"].items() if ctx(d) in t["owns"]},
            "owned_paths": t["owns"], "acceptance": t["acceptance"],
            "approved_risks": [r for r, d in {x["risk"]: x["decision"] for x in run.s["approvals"] if x["scope"] == t["id"]}.items() if d == "approved"],
            "upstream": {d: run.task(d).get("handoff", {}).get("summary", "") for d in t["depends_on"]},
            "handoff_template": str(ROOT / "templates" / "handoff.json")}


def cmd_next(run, a):
    ready, waiting = [], {}
    for t in run.s["tasks"]:
        if t["phase"] == run.current() and t["status"] in ("pending", "blocked", "failed"):
            b = start_blockers(run, t)
            if b:
                waiting[t["id"]] = b
            else:
                ready.append(t["id"])
    return {"phase": run.current(), "ready": ready, "waiting": waiting,
            "running": [t["id"] for t in run.s["tasks"] if t["status"] == "running"],
            "awaiting_review": [t["id"] for t in run.s["tasks"] if t["status"] == "submitted"]}


def cmd_assign(run, a):
    t = run.task(a.task)
    b = start_blockers(run, t)
    if b:
        raise TeamError(f"{t['id']} cannot start: " + "; ".join(b))
    return assignment(run, t)


def cmd_start(run, a):
    t = run.task(a.task)
    b = start_blockers(run, t)
    if a.execution == "native-subagent":
        cap = budget(run.s)["max_subagents"]
        if run.s.get("subagents_used", 0) >= cap:
            b.append(f"subagent budget ({cap}) is used up; run inline or ask the user to extend it")
        if t["specialist"] == ORCH:
            b.append("orchestrator tasks run inline")
        if not (a.invocation or "").strip():
            b.append("native-subagent execution requires --invocation with the id or name the harness returned")
    elif any(x["status"] == "running" and x["execution"]["kind"] == "inline" for x in run.s["tasks"]):
        b.append("the orchestrator can run only one inline task at a time")
    if b:
        raise TeamError(f"{t['id']} cannot start: " + "; ".join(b))
    if a.execution == "native-subagent":
        run.s["subagents_used"] = run.s.get("subagents_used", 0) + 1
    t["status"] = "running"
    t["attempts"] += 1
    t["execution"] = {"kind": a.execution, "invocation": a.invocation if a.execution == "native-subagent" else None,
                      "workspace": a.workspace, "started": now()}
    t.pop("handoff", None)
    run.log(f"started {t['id']} ({exec_label(t)})")
    run.save()
    return assignment(run, t)


def validate_handoff(t, h):
    err = []
    if h.get("task_id") != t["id"]:
        err.append("task_id does not match")
    if h.get("status") not in ("completed", "blocked", "failed"):
        err.append("status must be completed, blocked or failed")
    if not str(h.get("summary", "")).strip():
        err.append("summary is required")
    for k in ("files_changed", "evidence", "acceptance", "blockers", "deviations", "proposed_changes", "findings"):
        if not isinstance(h.get(k, []), list):
            err.append(f"{k} must be a list")
    if err:
        raise TeamError("invalid handoff: " + "; ".join(err))
    for f in h.get("files_changed", []):
        try:
            if not any(covers(o, f) for o in t["owns"]):
                err.append(f"'{f}' is outside the owned paths")
        except TeamError as e:
            err.append(str(e))
    for f in h.get("findings", []):
        if not isinstance(f, dict) or f.get("severity") not in ("critical", "high", "medium", "low", "info") or not f.get("description"):
            err.append("each finding needs severity (critical|high|medium|low|info) and description")
    if h["status"] == "completed":
        if not h.get("evidence"):
            err.append("a completed task needs evidence")
        if h.get("blockers"):
            err.append("a completed task cannot have blockers")
        met = {x.get("criterion") for x in h.get("acceptance", []) if isinstance(x, dict) and x.get("met") is True}
        err += [f"acceptance criterion not met: {c}" for c in t["acceptance"] if c not in met]
    elif not h.get("blockers"):
        err.append(f"a {h['status']} task must list blockers")
    if err:
        raise TeamError("invalid handoff: " + "; ".join(err))


def cmd_submit(run, a):
    t = run.task(a.task)
    if t["status"] != "running":
        raise TeamError(f"{t['id']} is {t['status']}; only a running task can submit")
    h = json.loads(Path(a.handoff).read_text(encoding="utf-8"))
    validate_handoff(t, h)
    t["handoff"] = h
    t["status"] = "submitted" if h["status"] == "completed" else h["status"]
    t["execution"]["finished"] = now()
    run.log(f"{t['id']} submitted: {h['status']}")
    run.save()
    return {"task": t["id"], "status": t["status"]}


def cmd_review(run, a):
    t = run.task(a.task)
    if t["status"] != "submitted":
        raise TeamError(f"{t['id']} is {t['status']}; only a submitted task can be reviewed")
    if a.reject:
        if not a.note:
            raise TeamError("rejecting requires --note")
        t["status"] = "failed"
    else:
        if t["handoff"].get("deviations") and not a.note:
            raise TeamError("this handoff reports deviations; record how they were resolved with --note")
        t["status"] = "done"
    t["note"] = a.note or ""
    run.log(f"{t['id']} review: {t['status']} {t['note']}".strip())
    run.save()
    return {"task": t["id"], "status": t["status"]}


def cmd_reset(run, a):
    t = run.task(a.task)
    if t["status"] not in ("blocked", "failed", "running"):
        raise TeamError(f"{t['id']} is {t['status']}; nothing to reset")
    t.update(status="pending", attempts=0, note=a.note)
    t.pop("execution", None)
    t.pop("handoff", None)
    run.log(f"{t['id']} reset: {a.note}")
    run.save()
    return {"task": t["id"], "status": "pending"}


# ----------------------------------------------------------------- checks

def add_check(run, name, **kw):
    phase = run.current()
    if phase is None:
        raise TeamError("run is complete")
    c = {"name": name, "phase": phase, "at": now(), **kw}
    run.s["checks"].append(c)
    run.log(f"check '{name}': {c['result']}")
    run.save()
    return c


def cmd_run_check(run, a):
    command = a.command[1:] if a.command[:1] == ["--"] else a.command
    if not command:
        raise TeamError("give a command after '--'")
    if run.current() is None:
        raise TeamError("run is complete")
    try:
        r = subprocess.run(command, cwd=run.repo, capture_output=True, text=True, errors="replace", timeout=a.timeout)
        code, output = r.returncode, r.stdout + r.stderr
    except subprocess.TimeoutExpired:
        code, output = 124, f"timed out after {a.timeout}s"
    except OSError as e:
        code, output = 127, f"could not run command: {e}"
    logs = run.dir / "logs"
    logs.mkdir(exist_ok=True)
    log = logs / f"{len(run.s['checks']) + 1:03d}-{re.sub(r'[^A-Za-z0-9_-]', '_', a.name)}.log"
    log.write_text(output, encoding="utf-8")
    c = add_check(run, a.name, source="executed", command=" ".join(command), exit_code=code,
                  result="passed" if code == 0 else "failed", log=f"logs/{log.name}",
                  sha256=hashlib.sha256(log.read_bytes()).hexdigest())
    return {**c, "tail": "\n".join(output.splitlines()[-30:])}


def cmd_record_check(run, a):
    if not a.evidence.strip():
        raise TeamError("evidence is required")
    return add_check(run, a.name, source="self-reported", result=a.result, evidence=a.evidence)


def latest_checks(state, phase=None):
    latest = {}
    for c in state["checks"]:
        if not c.get("stale") and (phase is None or c["phase"] == phase):
            latest[(c["phase"], c["name"])] = c
    return list(latest.values())


# ------------------------------------------------------------------ gates

def doc_problems(run, doc):
    f = run.dir / doc
    if not f.exists():
        return [f"{doc} is missing"]
    text = f.read_text(encoding="utf-8")
    m = STATUS_RE.search(text)
    if not m:
        return [f"{doc} has no 'Document status:' line"]
    status, reason = m.groups()
    if status == "pending":
        return [f"{doc} is still pending"]
    if status == "not-applicable":
        if doc not in POLICY["conditional_docs"]:
            return [f"{doc} is required and cannot be not-applicable"]
        if doc_applies(doc, run.s["traits"]):
            return [f"{doc} is required by this run's traits"]
        return [] if reason else [f"{doc} needs a reason for being not applicable"]
    out = []
    if PLACEHOLDER_RE.search(text):
        out.append(f"{doc} still contains template placeholders")
    want = re.findall(r"^## .+$", template(doc), re.M)
    have = set(re.findall(r"^## .+$", text, re.M))
    out += [f"{doc} is missing section '{h}'" for h in want if h not in have]
    return out


def decisions_body(run):
    f = run.dir / "DECISIONS.md"
    if not f.exists():
        return ""
    return STATUS_RE.sub("", f.read_text(encoding="utf-8")).rstrip()


def gate_problems(run, phase):
    s = run.s
    if phase not in s["phases"]:
        raise TeamError(f"unknown phase '{phase}'")
    if phase != run.current():
        return [f"'{phase}' is {s['phases'][phase]['status']}; the current phase is '{run.current()}'"]
    out = [f"{t['id']} is {t['status']}" for t in s["tasks"] if t["phase"] == phase and t["status"] != "done"]
    for doc in PHASE_INFO[phase]["docs"]:
        out += doc_problems(run, doc)
    if s["decisions_snapshot"] and not decisions_body(run).startswith(s["decisions_snapshot"]):
        out.append("DECISIONS.md history was rewritten; restore earlier entries and append a superseding one")
    g = POLICY["gate_approvals"].get(phase)
    if g and POLICY["workflows"][s["workflow"]]["writes_code"]:
        out += [f"needs human approval for '{r}' (scope '{phase}')" for r in missing_approvals(s, phase, [g])]
    checks = latest_checks(s, phase)
    out += [f"check '{c['name']}' failed" for c in checks if c["result"] == "failed"]
    for c in checks:
        if c["source"] == "executed":
            log = run.dir / c["log"]
            if not log.exists() or hashlib.sha256(log.read_bytes()).hexdigest() != c["sha256"]:
                out.append(f"log for check '{c['name']}' is missing or altered")
    if PHASE_INFO[phase].get("requires_check") and POLICY["workflows"][s["workflow"]]["writes_code"]:
        if not any(c["result"] == "passed" for c in checks):
            out.append("no passing check recorded in this phase")
    if phase in ("bugbot", "security") and POLICY["workflows"][s["workflow"]]["writes_code"]:
        for t in s["tasks"]:
            if t["phase"] == phase:
                for f in t.get("handoff", {}).get("findings", []):
                    if f["severity"] in ("critical", "high") and not f.get("accepted_by_user"):
                        out.append(f"open {f['severity']} finding: {f['description']}")
    if phase == "delivery":
        for p in PHASES[:-1]:
            if s["phases"][p]["status"] == "passed":
                for doc in PHASE_INFO[p]["docs"]:
                    out += doc_problems(run, doc)
        rep = run.dir / "ENGINEERING_REPORT.md"
        if rep.exists() and s.get("report_sha256") != hashlib.sha256(rep.read_bytes()).hexdigest():
            out.append("ENGINEERING_REPORT.md was not produced by 'teamctl report' or was edited afterwards")
    return out


def cmd_gate(run, a):
    problems = gate_problems(run, a.phase)
    if problems:
        raise TeamError(f"gate '{a.phase}' blocked:\n- " + "\n- ".join(problems))
    run.s["phases"][a.phase] = {"status": "passed", "note": f"verified {now()}"}
    if run.s["phases"]["architecture"]["status"] == "passed" or run.s["decisions_snapshot"]:
        run.s["decisions_snapshot"] = decisions_body(run)
    run.log(f"gate {a.phase} passed")
    run.save()
    return {"phase": a.phase, "status": "passed", "next": run.current()}


def cmd_reopen(run, a):
    s = run.s
    if a.phase not in s["phases"] or s["phases"][a.phase]["status"] == "skipped":
        raise TeamError(f"cannot reopen '{a.phase}'")
    if any(t["status"] == "running" for t in s["tasks"]):
        raise TeamError("finish or reset running tasks before reopening a phase")
    if s.get("rework_used", 0) >= budget(s)["max_rework"]:
        raise TeamError("rework budget is used up; report the open problems or ask the user to extend it")
    s["rework_used"] = s.get("rework_used", 0) + 1
    later = PHASES[PHASES.index(a.phase):]
    for p in later:
        if s["phases"][p]["status"] == "passed":
            s["phases"][p] = {"status": "pending", "note": f"reopened: {a.note}"}
    for t in s["tasks"]:
        # Implementation work stays done; add a fix task with 'plan --file'. Verification reruns.
        if t["phase"] in later and (t["phase"] != "implementation" or t["id"] in split(a.tasks)):
            t.update(status="pending", attempts=0)
            t.pop("execution", None)
            t.pop("handoff", None)
    for c in s["checks"]:
        if c["phase"] in later:
            c["stale"] = True
    s["approvals"] = [x for x in s["approvals"] if x["scope"] not in later]
    s.pop("report_sha256", None)
    run.log(f"reopened {a.phase}: {a.note}")
    run.save()
    return {"current": run.current()}


def cmd_extend(run, a):
    if a.subagents < 0 or a.rework < 0 or not (a.subagents or a.rework):
        raise TeamError("give a positive --subagents or --rework")
    if not a.evidence.strip():
        raise TeamError("evidence of the user's approval is required")
    run.s["extra_subagents"] = run.s.get("extra_subagents", 0) + a.subagents
    run.s["extra_rework"] = run.s.get("extra_rework", 0) + a.rework
    run.log(f"budget extended by {a.subagents} subagents and {a.rework} rework rounds: {a.evidence}")
    run.save()
    return budget(run.s)


# ----------------------------------------------------------------- report

def changed_files(run):
    base = run.s.get("baseline")
    files = {}
    if base:
        diff = git(run.repo, "diff", "--name-status", "--no-renames", "--relative", base) or ""
        for line in diff.splitlines():
            st, path = line.split("\t", 1)
            files[path] = {"A": "created", "M": "modified", "D": "deleted"}.get(st[0], st)
    elif git(run.repo, "rev-parse", "--is-inside-work-tree"):
        for path in (git(run.repo, "ls-files") or "").splitlines():
            files[path] = "created"
    for path in (git(run.repo, "ls-files", "--others", "--exclude-standard") or "").splitlines():
        files[path] = "created"
    if git(run.repo, "rev-parse", "--is-inside-work-tree"):
        return "git", sorted(files.items())
    reported = sorted({f for t in run.s["tasks"] for f in t.get("handoff", {}).get("files_changed", [])})
    return "task handoffs (no git repository)", [(f, "changed") for f in reported]


def cmd_report(run, a):
    s = run.s
    notes = json.loads(Path(a.notes).read_text(encoding="utf-8"))
    for k in ("summary", "how_to_run", "limitations"):
        if k not in notes:
            raise TeamError(f"report notes need '{k}'")
    open_phases = [p for p in PHASES[:-1] if s["phases"][p]["status"] == "pending"]
    open_tasks = [t["id"] for t in s["tasks"] if t["status"] != "done"]
    complete = not open_phases and not open_tasks
    outcome = "All required phases passed verification." if complete else \
        "INCOMPLETE. Open phases: " + (", ".join(open_phases) or "none") + ". Open tasks: " + (", ".join(open_tasks) or "none") + "."
    phases = "\n".join(f"- {p}: {'closed by the delivery gate' if p == 'delivery' and complete else v['status']}"
                       + (f" ({v['note']})" if v.get("note") else "") for p, v in s["phases"].items())
    team = "\n".join(f"- {t['id']} {t['title']}: {t['specialist']}, {t['status']}, {exec_label(t)}" for t in s["tasks"])
    src, files = changed_files(run)
    files = [f for f in files if f[0] != ctx("ENGINEERING_REPORT.md")]
    flist = f"Source: {src}\n\n" + ("\n".join(f"- {st}: `{p}`" for p, st in files) or "No changed files recorded.")
    checks = []
    for c in latest_checks(s):
        if c["source"] == "executed":
            checks.append(f"- [{c['phase']}] {c['name']}: {c['result']} (executed `{c['command']}`, exit code {c['exit_code']}, log `{c['log']}`)")
        else:
            checks.append(f"- [{c['phase']}] {c['name']}: {c['result']} (self-reported: {c['evidence']})")
    findings = [f"- {f['severity']}: {f['description']}" + (f" (accepted by user: {f['accepted_by_user']})" if f.get("accepted_by_user") else "")
                for t in s["tasks"] for f in t.get("handoff", {}).get("findings", [])]
    devs = [f"- {t['id']}: {d} (resolution: {t.get('note', '')})" for t in s["tasks"] for d in t.get("handoff", {}).get("deviations", [])]
    lims = notes["limitations"] if isinstance(notes["limitations"], list) else [notes["limitations"]]
    vals = {"outcome": outcome, "summary": notes["summary"], "phases": phases, "execution": team or "No tasks.",
            "files": flist, "checks": "\n".join(checks) or "No checks were run.",
            "findings": "\n".join(findings + devs) or "None recorded.",
            "limitations": "\n".join(f"- {x}" for x in lims) or "None reported.", "how_to_run": notes["how_to_run"]}
    text = template("ENGINEERING_REPORT.md").replace("Document status: pending", "Document status: ready")
    text = re.sub(r"\{\{(\w+)\}\}", lambda m: vals[m.group(1)], text)
    f = run.dir / "ENGINEERING_REPORT.md"
    f.write_text(text, encoding="utf-8")
    s["report_sha256"] = hashlib.sha256(f.read_bytes()).hexdigest()
    run.log("report generated")
    run.save()
    return {"report": str(f), "complete": complete}


# -------------------------------------------------------------- reference

def render_reference():
    P = POLICY
    o = ["# Orchestration policy reference", "",
         "Generated from `core/policy.json` by `teamctl reference`. Do not edit by hand.", "", "## Traits", ""]
    o += [f"- `{k}`: {v}" for k, v in P["traits"].items()]
    o += ["", "## Lifecycle phases", "", "| Phase | Required documents | Allowed task kinds |", "| --- | --- | --- |"]
    o += [f"| {p['id']} | {', '.join(p['docs']) or '-'} | {', '.join(P['phase_kinds'][p['id']])} |" for p in P["phases"]]
    o += [""] + [f"- `{d}` is required only with: {', '.join(t)}." for d, t in P["conditional_docs"].items()]
    o += ["- Integration and QA need at least one passing check when code changes.", "", "## Workflows", ""]
    for w, wf in P["workflows"].items():
        o += [f"### {w}", "", "Phases: " + ", ".join(wf["phases"]), "", "| Specialist | Selected when |", "| --- | --- |"]
        for sid in P["specialists"]:
            r = wf["selection"].get(sid, [])
            o.append(f"| {sid} | {'always' if r == 'always' else ('any of ' + ', '.join(r)) if r else 'never'} |")
        o.append("")
    o += ["## Specialists", "", "| Specialist | Task kinds | Owns documents |", "| --- | --- | --- |"]
    o += [f"| {k} | {', '.join(P['kind_permissions'][v['kind']])} | {', '.join(v['owns_docs']) or '-'} |" for k, v in P["specialists"].items()]
    o += ["", f"When the owner of a required document is not selected, the orchestrator produces it. "
          f"A task gets at most {P['max_attempts']} attempts.", "", "## Budgets", "",
          "| Budget | Subagent launches | Parallel tasks | Rework rounds | Approach |", "| --- | --- | --- | --- | --- |"]
    o += [f"| {k}{' (default)' if k == P['default_budget'] else ''} | {v['max_subagents']} | {v['max_parallel']} | {v['max_rework']} | {v['summary']} |"
          for k, v in P["budgets"].items()]
    o += ["", "## Modes", ""]
    for m, v in P["modes"].items():
        o.append(f"- `{m}`: phases {', '.join(v['phases'])}. Extra approvals: {', '.join(v['extra_approvals']) or 'none'}.")
    o += ["", "## Approvals", "", "Mandatory in every mode:", ""]
    o += [f"- `{k}`: {v}" for k, v in P["approvals"]["mandatory"].items()]
    o += ["", "Additional in supervised mode:", ""] + [f"- `{k}`: {v}" for k, v in P["approvals"]["supervised"].items()]
    return "\n".join(o) + "\n"


# -------------------------------------------------------------------- CLI

def build_parser():
    ap = argparse.ArgumentParser(prog="teamctl", description=__doc__)
    ap.add_argument("--repo", default=".", help="target repository root (default: current directory)")
    sub = ap.add_subparsers(dest="cmd", required=True)

    def c(name, help_, fn=None):
        p = sub.add_parser(name, help=help_)
        p.set_defaults(fn=fn)
        return p

    c("route", "suggest workflow, mode and traits for a request").add_argument("request")
    p = c("select", "preview specialist selection and the draft plan")
    q = c("init", "start a run and create project-context/", cmd_init)
    for x in (p, q):
        x.add_argument("--workflow", required=True, choices=list(POLICY["workflows"]))
        x.add_argument("--mode", default=POLICY["default_mode"], choices=list(POLICY["modes"]))
        x.add_argument("--traits", default="", help="comma-separated traits")
        x.add_argument("--strategy", default="sequential", choices=POLICY["strategies"])
        x.add_argument("--budget", default=POLICY["default_budget"], choices=list(POLICY["budgets"]))
    q.add_argument("--request", required=True)
    q.add_argument("--include", default="")
    q.add_argument("--exclude", default="")
    q.add_argument("--reason", default="")
    q.add_argument("--new-run", action="store_true")
    c("reference", "print the generated policy reference")
    c("status", "show the run ledger", lambda r, a: r.s)
    p = c("plan", "show or replace the task plan", cmd_plan)
    p.add_argument("--file")
    p.add_argument("--strategy", choices=POLICY["strategies"])
    c("next", "list tasks that can start", cmd_next)
    c("assign", "preview a task assignment", cmd_assign).add_argument("task")
    p = c("start", "record that a task started", cmd_start)
    p.add_argument("task")
    p.add_argument("--execution", required=True, choices=POLICY["execution_kinds"])
    p.add_argument("--invocation")
    p.add_argument("--workspace", default="shared")
    p = c("submit", "record a task handoff", cmd_submit)
    p.add_argument("task")
    p.add_argument("--handoff", required=True)
    p = c("review", "accept or reject a submitted task", cmd_review)
    p.add_argument("task")
    p.add_argument("--reject", action="store_true")
    p.add_argument("--note")
    p = c("reset", "reset a stuck task after escalation", cmd_reset)
    p.add_argument("task")
    p.add_argument("--note", required=True)
    p = c("approve", "record a human approval decision", cmd_approve)
    p.add_argument("scope", help="task id or phase")
    p.add_argument("risk")
    p.add_argument("--evidence", required=True)
    p.add_argument("--deny", action="store_true")
    p = c("run-check", "execute a command and record its real result", cmd_run_check)
    p.add_argument("name")
    p.add_argument("--timeout", type=int, default=1800)
    p.add_argument("command", nargs=argparse.REMAINDER)
    p = c("record-check", "record a manual or unavailable check", cmd_record_check)
    p.add_argument("name")
    p.add_argument("--result", required=True, choices=["passed", "failed", "not-run"])
    p.add_argument("--evidence", required=True)
    c("gate", "verify and close a phase", cmd_gate).add_argument("phase")
    p = c("reopen", "reopen a phase and everything after it", cmd_reopen)
    p.add_argument("phase")
    p.add_argument("--note", required=True)
    p.add_argument("--tasks", default="", help="implementation tasks to rerun")
    p = c("extend-budget", "raise budget limits after the user approves", cmd_extend)
    p.add_argument("--subagents", type=int, default=0)
    p.add_argument("--rework", type=int, default=0)
    p.add_argument("--evidence", required=True)
    c("report", "generate ENGINEERING_REPORT.md from the ledger", cmd_report).add_argument("--notes", required=True)
    return ap


def main(argv=None):
    a = build_parser().parse_args(argv)
    try:
        if a.cmd == "reference":
            print(render_reference(), end="")
            return 0
        if a.cmd == "route":
            out = route(a.request)
        elif a.cmd == "select":
            traits = split(a.traits)
            check_inputs(a.workflow, a.mode, traits)
            chosen, excluded = select(a.workflow, traits, a.mode)
            tasks = draft_tasks(a.workflow, a.mode, traits, chosen)
            validate_tasks(tasks, {"workflow": a.workflow, "mode": a.mode, "specialists": chosen})
            out = {"specialists": chosen, "excluded": excluded, "phases": active_phases(a.workflow, a.mode),
                   "tasks": tasks, "waves": schedule(tasks, a.strategy, POLICY["budgets"][a.budget]["max_parallel"])}
        else:
            run = Run(a.repo)
            if a.cmd != "init":
                run.load()
            out = a.fn(run, a)
    except (TeamError, OSError, json.JSONDecodeError, KeyError, TypeError, AttributeError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 1
    print(json.dumps(out, indent=2))
    return 1 if a.cmd == "run-check" and out["result"] == "failed" else 0


if __name__ == "__main__":
    sys.exit(main())
