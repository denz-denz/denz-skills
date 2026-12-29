#!/usr/bin/env python3
"""Create skills and keep the generated files in step. No dependencies.

  python3 scripts/skills.py new <name> "<description>" [--user-only]
  python3 scripts/skills.py sync     regenerate everything derived
  python3 scripts/skills.py check    fail if anything is stale or unfinished

You edit:   SKILL.md, evals/, the plugin README, .claude-plugin/plugin.json
Generated:  .codex-plugin/plugin.json, both marketplace.json plugin lists,
            the invocation policy in openai.yaml, the root README table
"""
import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PLUGINS = ROOT / "plugins"
START, END = "<!-- skills:start -->", "<!-- skills:end -->"


def dump(data):
    return json.dumps(data, indent=2, ensure_ascii=False) + "\n"


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def names():
    return sorted(p.parent.parent.name for p in PLUGINS.glob("*/.claude-plugin/plugin.json"))


def frontmatter(name):
    path = PLUGINS / name / "skills" / name / "SKILL.md"
    if not path.is_file():
        sys.exit(f"{name}: missing {path.relative_to(ROOT)}")
    match = re.match(r"---\n(.*?)\n---\n", path.read_text(encoding="utf-8"), re.S)
    if not match:
        sys.exit(f"{name}: SKILL.md has no frontmatter")
    return match.group(1)


def generated():
    """Return {path: expected content} for every generated file."""
    out, manifests = {}, {}
    for name in names():
        folder = PLUGINS / name
        manifest = manifests[name] = load(folder / ".claude-plugin/plugin.json")
        front = frontmatter(name)
        if manifest.get("name") != name or not re.search(rf"^name: *{re.escape(name)} *$", front, re.M):
            sys.exit(f"{name}: folder, plugin.json and SKILL.md names must match")
        out[folder / ".codex-plugin/plugin.json"] = dump({**manifest, "skills": "./skills/"})

        user_only = re.search(r"^disable-model-invocation: *true *$", front, re.M)
        path = folder / "skills" / name / "agents/openai.yaml"
        text, count = re.subn(
            r"(allow_implicit_invocation:) *\w+",
            r"\1 " + ("false" if user_only else "true"),
            path.read_text(encoding="utf-8"),
        )
        if count != 1:
            sys.exit(f"{name}: openai.yaml needs one allow_implicit_invocation line")
        out[path] = text

    # Marketplaces: keep hand-set fields such as category on existing entries.
    path = ROOT / ".claude-plugin/marketplace.json"
    market = load(path)
    old = {p["name"]: p for p in market["plugins"]}
    market["plugins"] = [
        {"category": "productivity", **old.get(n, {}), "name": n,
         "source": f"./plugins/{n}", "description": manifests[n]["description"]}
        for n in names()
    ]
    out[path] = dump(market)

    path = ROOT / ".agents/plugins/marketplace.json"
    market = load(path)
    old = {p["name"]: p for p in market["plugins"]}
    market["plugins"] = [
        {"policy": {"installation": "AVAILABLE", "authentication": "ON_INSTALL"},
         "category": "Productivity", **old.get(n, {}), "name": n,
         "source": {"source": "local", "path": f"./plugins/{n}"}}
        for n in names()
    ]
    out[path] = dump(market)

    path = ROOT / "README.md"
    before, rest = path.read_text(encoding="utf-8").split(START)
    after = rest.split(END)[1]
    rows = "".join(
        "| [`{}`](plugins/{}/) | {} |\n".format(n, n, manifests[n]["description"].replace("|", "\\|"))
        for n in names()
    )
    out[path] = f"{before}{START}\n| Skill | What it does |\n|---|---|\n{rows}{END}{after}"
    return out


def stale():
    return {p: t for p, t in generated().items()
            if not p.is_file() or p.read_text(encoding="utf-8") != t}


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def sync():
    changed = stale()
    for path, text in changed.items():
        write(path, text)
        print("updated", path.relative_to(ROOT))
    if not changed:
        print("already in sync")


def new(name, description, user_only):
    if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", name) or len(name) > 64:
        sys.exit("name must be lowercase words joined by hyphens, 64 characters at most")
    description = " ".join(description.split())
    if not description:
        sys.exit("description can't be empty")
    folder = PLUGINS / name
    if folder.exists():
        sys.exit(f"{folder.relative_to(ROOT)} already exists")

    quoted = json.dumps(description, ensure_ascii=False)  # also valid YAML
    flag = "disable-model-invocation: true\n" if user_only else ""
    prompt = f"/{name}:{name} TODO: a request" if user_only else "TODO: a request that should trigger the skill"
    write(folder / ".claude-plugin/plugin.json", dump({
        "name": name, "version": "0.1.0", "description": description,
        "author": {"name": "denz-skills contributors"}, "license": "MIT", "keywords": [],
    }))
    write(folder / "README.md", f"# {name}\n\n{description}\n\nTODO: how to use it, with an example.\n")
    skill = folder / "skills" / name
    write(skill / "SKILL.md",
          f"---\nname: {name}\ndescription: {quoted}\nlicense: MIT\n{flag}---\n\n"
          f"# {name}\n\nTODO: instructions for the agent.\n")
    write(skill / "agents/openai.yaml",
          f'interface:\n  display_name: "{name}"\n  short_description: {quoted}\n'
          f'  default_prompt: "Use ${name}."\n\npolicy:\n  allow_implicit_invocation: true\n')
    case = folder / "evals/basic"
    write(case / "prompt.md", f"---\nmax_turns: 5\n---\n\n{prompt}\n")
    write(case / "graders/criteria.md",
          "---\ntype: llm\n---\n\nPASS if TODO.\nFAIL otherwise.\n")
    print(f"created plugins/{name}/")
    sync()
    print("Next: replace each TODO, then run: python3 scripts/skills.py check")


def check():
    problems = [f"stale (run sync): {p.relative_to(ROOT)}" for p in stale()]
    for name in names():
        folder = PLUGINS / name
        if not any((folder / "evals").glob("*/prompt.md")):
            problems.append(f"no evals: plugins/{name}/evals/")
        for path in sorted(folder.rglob("*")):
            if (path.is_file() and path.suffix in {".md", ".json", ".yaml"}
                    and "results" not in path.relative_to(folder).parts
                    and re.search(r"\bTODO\b", path.read_text(encoding="utf-8"))):
                problems.append(f"unfinished TODO: {path.relative_to(ROOT)}")
    if problems:
        sys.exit("\n".join(problems))
    print(f"ok: {len(names())} skill(s)")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    add = sub.add_parser("new")
    add.add_argument("name")
    add.add_argument("description")
    add.add_argument("--user-only", action="store_true", help="only the user can start it")
    sub.add_parser("sync")
    sub.add_parser("check")
    args = parser.parse_args()
    if args.command == "new":
        new(args.name, args.description, args.user_only)
    else:
        {"sync": sync, "check": check}[args.command]()


if __name__ == "__main__":
    main()
