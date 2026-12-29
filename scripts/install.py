#!/usr/bin/env python3
"""Install the AI Engineering Team for one or more harnesses, and generate adapters."""
import argparse
import sys

sys.dont_write_bytecode = True
import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
POLICY = json.loads((ROOT / "core" / "policy.json").read_text(encoding="utf-8"))
NAME = POLICY["skill_name"]
BUNDLE = ["SKILL.md", "LICENSE", "core", "scripts", "skills", "workflows", "rules", "templates", "adapters"]
MARKER = ".aet-install.json"
TAG = "Managed by ai-engineering-team installer."

# harness: (project skills, user skills, project agents, user agents)
HARNESSES = {
    "claude-code": (".claude/skills", ".claude/skills", ".claude/agents", ".claude/agents"),
    "codex": (".agents/skills", ".agents/skills", ".codex/agents", ".codex/agents"),
    "cursor": (".cursor/skills", ".cursor/skills", ".cursor/agents", ".cursor/agents"),
    "opencode": (".opencode/skills", ".config/opencode/skills", ".opencode/agents", ".config/opencode/agents"),
    "generic": (".agents/skills", ".agents/skills", None, None),
}


def adapter(harness, sid):
    spec = POLICY["specialists"][sid]
    name = POLICY["agent_prefix"] + sid
    desc = f"AI Engineering Team {spec['title']}. {spec['summary']} Use only when the ai-engineering-team orchestrator assigns a task."
    body = (f"You are the {spec['title']} on an engineering team coordinated by an orchestrator.\n\n"
            "1. Read the skill file named in the `skill` field of your assignment and follow it.\n"
            "2. Read the rules and project documents listed in the assignment.\n"
            "3. Do only the assigned task, inside its owned paths. Do not delegate.\n"
            "4. If the assignment or skill path is missing, stop and report that.\n"
            "5. End your reply with the handoff JSON object.\n")
    q = json.dumps
    if harness == "codex":
        return f"{name}.toml", f"# {TAG}\nname = {q(name)}\ndescription = {q(desc)}\ndeveloper_instructions = \"\"\"\n{body}\"\"\"\n"
    head = {
        "claude-code": f"name: {name}\ndescription: {q(desc)}\nmodel: inherit\ndisallowedTools: Agent\n",
        "cursor": f"name: {name}\ndescription: {q(desc)}\nmodel: inherit\n",
        "opencode": f"description: {q(desc)}\nmode: subagent\n",
    }[harness]
    return f"{name}.md", f"---\n# {TAG}\n{head}---\n\n{body}"


def adapters(harness):
    return dict(adapter(harness, sid) for sid in POLICY["specialists"])


def locations(harness, scope, target):
    ps, us, pa, ua = HARNESSES[harness]
    base = Path.home() if scope == "user" else Path(target).resolve()
    s, a = (us, ua) if scope == "user" else (ps, pa)
    return base / s / NAME, (base / a if a else None)


def managed_skill(d):
    return (d / MARKER).exists()


def managed_agent(f):
    return TAG in f.read_text(encoding="utf-8", errors="replace")[:200]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("action", choices=["install", "uninstall", "generate"])
    ap.add_argument("--harness", action="append", choices=list(HARNESSES))
    ap.add_argument("--scope", choices=["project", "user"], default="project")
    ap.add_argument("--target", default=".", help="project root for --scope project")
    ap.add_argument("--no-agents", action="store_true", help="install the skill only")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args(argv)

    if a.action == "generate":
        for h, loc in HARNESSES.items():
            if loc[2]:
                d = ROOT / "adapters" / h / "agents"
                shutil.rmtree(d, ignore_errors=True)
                d.mkdir(parents=True)
                for fn, text in adapters(h).items():
                    (d / fn).write_text(text, encoding="utf-8")
        (ROOT / "rules" / "orchestration-policy.md").write_text(
            __import__("teamctl").render_reference(), encoding="utf-8")
        print("generated adapters and rules/orchestration-policy.md")
        return 0

    if not a.harness:
        ap.error("--harness is required")
    hs = list(dict.fromkeys(a.harness))
    plan = []
    for h in hs:
        skill, agents = locations(h, a.scope, a.target)
        files = {agents / fn: t for fn, t in adapters(h).items()} if agents else {}
        plan.append((h, skill, files))

    if a.action == "install":
        clashes = [str(s) for _, s, _ in plan if (s.exists() or s.is_symlink()) and not managed_skill(s)]
        if not a.no_agents:
            clashes += [str(f) for _, _, fs in plan for f in fs if f.exists() and not managed_agent(f)]
        if clashes:
            print("refusing to overwrite files not created by this installer:\n" + "\n".join(clashes), file=sys.stderr)
            return 1

    for h, skill, files in plan:
        if a.no_agents and a.action == "install":
            files = {}
        print(f"[{h}] {a.action} {skill} (+{len(files)} agent files)")
        if a.dry_run:
            continue
        if skill.exists() and managed_skill(skill):
            shutil.rmtree(skill)
        for f in files:
            if f.exists() and managed_agent(f):
                f.unlink()
        if a.action == "uninstall":
            continue
        skill.mkdir(parents=True)
        for item in BUNDLE:
            src = ROOT / item
            if src.is_dir():
                shutil.copytree(src, skill / item, ignore=shutil.ignore_patterns("__pycache__"))
            else:
                shutil.copy2(src, skill / item)
        (skill / MARKER).write_text(json.dumps({"version": POLICY["version"]}) + "\n", encoding="utf-8")
        for f, t in files.items():
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_text(t, encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
