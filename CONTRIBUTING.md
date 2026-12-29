# Contributing

You can fork this repo and change anything, or open a pull request to share a change.

## Edit a skill

The behaviour lives in one Markdown file: `plugins/<name>/skills/<name>/SKILL.md`. To customize `adhd`, change its rules there. For example, replace "3 lines or fewer" with your own limit, including in the description and in the `max-3-lines` graders.

Try your local copy in Claude Code without installing it:

```bash
claude --plugin-dir ./plugins/adhd
```

## Test a change

Validating is free. Evals call Claude on your own account and cost money.

```bash
claude plugin validate plugins/adhd
claude plugin eval plugins/adhd --runs 3 -j 4 --no-publish --max-cost-usd 5
```

Each folder in `plugins/<name>/evals/` is one case: `prompt.md` is what the user types, and each file in `graders/` is a check. By default, every case also runs without the plugin so you can see what the skill adds.

The evals don't cover `more`, `stop adhd` or long sessions. Check those by hand.

## Add a skill

```bash
python3 scripts/skills.py new my-skill "What it does and when to use it"
```

Add `--user-only` if only the user should be able to start it, like `adhd`. This creates `plugins/my-skill/`, adds it to both marketplaces and lists it in the root README.

Then:

1. Replace every `TODO`. Most of the work is in `SKILL.md`.
2. Add eval cases for typical requests, edge cases and things the skill must never do. Each is a new folder in `evals/`.
3. Run `python3 scripts/skills.py check`.

## Change a skill's details

Edit the version, description or keywords in `plugins/<name>/.claude-plugin/plugin.json`, then run `python3 scripts/skills.py sync`. It updates the Codex manifest, both marketplaces and the README table. Don't edit those by hand.

The description in `SKILL.md` is separate: agents read it to decide when to use the skill.

## Pull requests

Say what changed and why, and which agent and version you tested with. When behaviour changes, bump `version` in `.claude-plugin/plugin.json` and run `sync`. Don't include secrets or private transcripts.
