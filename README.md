# denz-skills

Independent, agent-agnostic skills in the open [Agent Skills](https://agentskills.io/specification) `SKILL.md` format.
Each skill is one `SKILL.md` written as plain Markdown instructions. The agent-specific files are thin, optional wrappers.

<!-- skills:start -->
| Skill | What it does |
|---|---|
| [`adhd`](plugins/adhd/) | Short, answer-first replies: the answer, then why, or where you're wrong. Type `more` for detail, `stop adhd` to turn it off. |
<!-- skills:end -->

---

## `adhd`

Built for learning quickly: checking your thinking, project deep dives and new codebases. Once you turn it on, the agent gives **the answer first, then why**, usually in 3 lines or fewer, with no preamble, recap or closing offer.

- **"So X does Y, right?"** starts with Yes, Partly or No, then says why, or where you're wrong.
- **"How does this work?"** gets a one-sentence gist and up to 4 bullets, with `file:line` references for code.

It ends with `(more?)` when it left useful detail out.

| You type | Effect |
|---|---|
| `/adhd` (Claude Code) or `$adhd` (Codex) | Turns short mode on for the rest of the session |
| `more` | Expands the last answer once, then goes back to short |
| `more <topic>` | Expands only that part |
| `stop adhd` | Turns it off |

It never cuts:

- Corrections, when you have something wrong.
- Safety warnings, for example on destructive commands.
- Required steps.
- Important uncertainty.
- Code, commands and file contents, which always stay complete.

It only runs when you call it. The agent cannot switch it on by itself.

> **This is an output style, not medical software.** The name refers to an answer style. It doesn't diagnose, treat or support any condition.

### Before / after

Real output from Claude Code (skill version 0.1.0), asking *"What's the difference between TCP and UDP?"*

**Without the skill** (15 lines, including a 7-row table):

> TCP and UDP are both transport-layer protocols that run on top of IP. TCP gives you a reliable, ordered connection, while UDP sends individual packets with minimal overhead and no guarantees.
>
> | | TCP | UDP |
> |---|---|---|
> | **Connection** | Handshake before data flows | None, just send |
> | **Reliability** | Lost data is detected and retransmitted | Lost packets are simply gone |
> | … | *(5 more rows)* | |
>
> **The tradeoff:** TCP's guarantees cost latency. The handshake adds a round trip … *(three more paragraphs on head-of-line blocking, use cases and QUIC)*

**With `/adhd`:**

> TCP sets up a connection and guarantees data arrives complete and in order, at the cost of extra latency. UDP just sends packets with no guarantee of delivery or order, so it's faster and lighter.
> Use TCP for web, email and file transfer; UDP for live video, voice, gaming and DNS.
> (more?)

A risky command keeps its warning (also real output):

> ```
> git fetch origin
> git push --force-with-lease origin your-branch:main
> ```
> ⚠️ This rewrites remote `main`: any commits there that aren't in your branch are dropped, and teammates' clones will diverge. Check what you'd lose first with `git log your-branch..origin/main`.

---

## Install

Pick **one** method per agent. The examples use `adhd`; swap in any skill name from the table above.

### Claude Code: plugin marketplace

```bash
claude plugin marketplace add denz-denz/denz-skills     # or a local path to this repo
claude plugin install adhd@denz-skills
```

Or from inside Claude Code, use `/plugin`, add the marketplace, then install `adhd`.
Invoke it with `/adhd`, or `/adhd:adhd` if another skill or command is also called `adhd`.

### Claude Code: `npx skills`

Requires Node.js 22.20 or later.

```bash
npx skills add denz-denz/denz-skills -a claude-code         # this project
npx skills add denz-denz/denz-skills -a claude-code -g      # all projects
```

Invoke it with `/adhd`.

### Codex: plugin marketplace (untested)

```bash
codex plugin marketplace add denz-denz/denz-skills
```

Then install `adhd` from `/plugins` in the Codex CLI, or from the Plugins directory in the ChatGPT desktop app. Start a new session, then invoke it with `$adhd`.

### Codex: `npx skills` (untested in Codex)

```bash
npx skills add denz-denz/denz-skills -a codex        # installs to .agents/skills/
```

Restart Codex, then invoke it with `$adhd`, or pick it from `/skills`.

### Other SKILL.md agents (untested)

Copy `plugins/adhd/skills/adhd/` into your agent's skills folder, or run `npx skills add denz-denz/denz-skills -a <agent>`. Invoke it however your agent runs skills by name.

The only setting that stops the agent from turning the skill on by itself is agent-specific. Elsewhere, the description asks the agent to use the skill only when called, but nothing enforces that.

### Any other LLM (chat apps, APIs, local models)

No skill support needed. Paste the text of [`SKILL.md`](plugins/adhd/skills/adhd/SKILL.md), without the `---` block at the top, into the system prompt or custom instructions. To print just that text:

```bash
sed '1,/^---$/d' plugins/adhd/skills/adhd/SKILL.md
```

Short mode is then on from the first message. How well it holds depends on the model.

---

## Tested

| Agent | Install method | Status |
|---|---|---|
| Claude Code 2.1.357 | Plugin marketplace (local path, project scope) | ✅ Tested |
| Claude Code 2.1.357 | `npx skills add` (local path) | ✅ Tested |
| Codex | Plugin marketplace | ⚠️ Untested (no Codex account) |
| Codex | `npx skills add` | ⚠️ Untested in Codex. The files install correctly to `.agents/skills/adhd/` |
| Others | Any | ⚠️ Untested |

What was tested in Claude Code with skill version 0.1.0, with and without the skill:

- A factual question
- Debugging
- A code request
- A risky command (force push)
- `more`
- `stop adhd`
- A 12-turn session, which stayed at 3 prose lines or fewer throughout
- A check that Claude doesn't turn the skill on by itself

Installing with `npx skills` from GitHub is untested; it was tested from a local path.

### Help test Codex

1. Install the skill with either Codex method above.
2. Run `$adhd`. Then ask a factual question, a debugging question, a code request and a risky command (for example "force push my branch over main").
3. Type `more`, then a new question, then `stop adhd`.
4. Check four things:
   - Answers are 3 lines or fewer.
   - Warnings and code are kept.
   - `more` expands the answer once.
   - `stop adhd` returns to normal answers.
5. Check that the skill doesn't start on its own when you just say "keep it short".

Open an issue with your results.

---

## Customize or contribute

Fork it and edit `SKILL.md`; there's no build step. To start a new skill, run `python3 scripts/skills.py new <name> "<description>"`. [CONTRIBUTING.md](CONTRIBUTING.md) covers trying local changes, running the evals and adding a skill.

---

## Repository layout

```
.claude-plugin/marketplace.json        Claude Code marketplace
.agents/plugins/marketplace.json       Codex marketplace
scripts/skills.py                      Creates skills and syncs generated files
CONTRIBUTING.md                        How to edit, test and add skills
plugins/adhd/
├── README.md                          Plugin summary
├── evals/                             Test cases for `claude plugin eval`
├── .claude-plugin/plugin.json         Claude Code plugin manifest
├── .codex-plugin/plugin.json          Codex plugin manifest
└── skills/adhd/
    ├── SKILL.md                       The skill (the only real content)
    └── agents/openai.yaml             Codex: allow_implicit_invocation: false
```

### A note on spec validation

`SKILL.md` includes `disable-model-invocation: true`, which is how Claude Code makes a skill run only when the user calls it. The strict Agent Skills validator (`skills-ref validate`) rejects any field outside the core spec, so it reports this one field. Everything else validates. Agents that don't know the field should ignore it, but that's untested outside Claude Code.

## License

MIT. See [LICENSE](LICENSE).
