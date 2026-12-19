# subagent-startup-cost

**Your rules file is loaded into every subagent you start — including the rules that
subagent cannot act on.** This is a method for measuring how much that costs you, and a
script that shows what is in scope.

Not a benchmark. One machine, one day, numbers you should reproduce rather than trust.

```bash
python audit.py                  # what your subagents load before doing anything
```

```
In scope from C:\Proyectos\my-project

                  chars  ~tokens  file
------------------------------------------------------------------------------
global            6,417    2,566  ~/.claude/CLAUDE.md
ancestor          4,122    1,648  C:\Proyectos\CLAUDE.md
project           6,205    2,482  C:\Proyectos\my-project\CLAUDE.md
memory            1,900      760  ~/.claude/projects/.../memory/MEMORY.md
------------------------------------------------------------------------------
TOTAL            18,644    7,457  in 4 file(s), 2.5 chars/token (es)

Every subagent you start pays this before it reads a line of your task.
Ten subagents in a session: 74,570 tokens of the same text.
```

Then follow **[PROTOCOL.md](PROTOCOL.md)**: measure the floor with a no-op, split the
file, measure again in a new session.

## What this is about

A cold subagent — one you spawn to review work you already did, so it has nothing to
defend — arrives with your entire rules hierarchy loaded. Conduct rules it can use.
Procedure rules it cannot: it does not invoke skills, spawn agents, write your memory or
talk to your user.

Measured here across one day, moving procedure out of `CLAUDE.md` and into files that
load on demand:

```
33,662 → 27,291 → 19,676 → 17,408 tokens to start one cold subagent
```

**−48%, with no rule deleted.** They stopped being paid for by an agent that could not
use them.

## What the audit script does, and does not

**Does:** walks the same hierarchy Claude Code walks — the global file, `rules/`, every
ancestor directory, the project itself, and the auto-memory index — and reports characters
and an estimate in tokens.

**Does not:** measure your agent. That takes spawning one, and the harness reports the
number. The script measures the *input* you are handing it. Both are in
[PROTOCOL.md](PROTOCOL.md).

**No dependencies.** Python 3.8+, standard library.

## The part that surprised me

Splitting the file was the boring half. The other half was finding that some of those
rules were also making the work *worse*.

One said the orchestrator must never edit a project file — always delegate to a cold
agent. Sound reasoning: after hours on a task you defend your own work instead of
reviewing it. But it fired on moving a paragraph from one file to another. Fifteen of
those in one day would have cost ~450,000 tokens to add zero judgment.

Another demanded four review skills before shipping. That day the work shipped with three
test suites green, a clean clone run from scratch, and two cold reviewers that caught five
wrong figures in documents already checked. None of the four skills ran, and the result
was better than the ritual.

> **A wrong guard is worse than no guard.** No guard costs you what it fails to catch. A
> wrong guard costs you that, plus what it destroys, plus the confidence that something is
> watching.

That is not a metaphor here. In a finance assistant built the week before, a guard meant
to catch numbers the model invented fired three times and was wrong three times — a
truncated numeral, a correct minus sign, and the numbering of a bulleted list. It deleted
three correct answers and never caught a single fabrication.

**So every rule now carries a trigger and an escape hatch.** An `always` with no written
exception is a guard with no measurement.

## Status

**Hypothesis, under test.** The direction reproduced four times in one day on one setup.
Whether the magnitude holds on other machines, other rule files and other agent
definitions is exactly what this repository is for.

If you run it, the number I want is not your total — it's **how much of your scope is
procedure your subagents cannot act on**. Open an issue with that ratio.

## Caveats

- Each measurement is one run, not an average, and not a controlled A/B in the same
  session. MCP servers connected between some of them; part of a delta may not be the cut.
- `subagent_tokens` is Claude Code's own counter and measures context. Whether it measures
  billing is not established, and prompt caching would make the two differ.
- The characters-per-token divisor is a lens, not a fact. Measured at 2.3–2.7 on Spanish
  markdown; English prose runs closer to 4.

## License

MIT. See [LICENSE](LICENSE).
