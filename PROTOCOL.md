# Measure it yourself

Four steps. The whole thing takes about ten minutes and costs roughly 40k tokens.

## 1. See what is in scope

```bash
python audit.py                       # from the directory you open sessions in
python audit.py /path/to/project
```

That is the input, not the cost. It tells you how much of what your subagents load
is text you wrote.

## 2. Measure the floor

Start a session in the directory you normally work from. Spawn one subagent with a
task that uses no tools:

```
Spawn a read-only subagent with exactly this prompt:

    "Use no tools. Reply with exactly this and nothing else: OK"

Report subagent_tokens.
```

**Why a no-op.** Anything the agent actually does adds its own cost and hides the
floor. This number is what you pay before any work happens. In one measured case it
was 69% of the total spend on a small task.

**Record which agent and which directory.** Both move the number. The same task from
a parent directory instead of the project directory measured 20% higher; the same
task with an all-tools agent instead of a four-tool one measured 33% higher. A floor
quoted without those two facts is not a floor.

## 3. Split the file

Open your rules file and ask one question of each section:

> **Can a subagent act on this?**

A cold subagent does not invoke skills, does not spawn other agents, does not write
your memory, does not install anything, and does not talk to your user. Every rule
about those things is loaded into it and cannot be used by it.

- **Stays:** conduct. Language, honesty, don't flatter me, verify the effect, never do
  anything irreversible without asking, secrets in `.env`, minimal diffs.
- **Moves:** procedure. Which skill to invoke, how to orchestrate, how to phrase a task
  for a human, how to search your memory, inventories and maps.

**Move it, do not delete it.** Put it in a file that is *not* named `CLAUDE.md`, in the
same directory, and leave a two-line pointer behind saying where it went and when to
read it. Nothing is lost; it stops being paid for by an agent that cannot use it.

Verify nothing was lost before you trust the number:

```bash
python -c "
o=[l.strip() for l in open('CLAUDE.md.bak',encoding='utf-8') if l.strip()]
n=set(l.strip() for f in ['CLAUDE.md','PROTOCOL.md'] for l in open(f,encoding='utf-8'))
missing=[l for l in o if l not in n]
print(len(o),'lines ->',len(missing),'missing')
for l in missing[:5]: print('  ',l[:70])
"
```

## 4. Measure again — in a new session

**Config changes do not apply to an open session.** Measuring from the same window
where you edited the file returns the old number and proves nothing. Close it, open a
new session **in the same directory**, and run the same no-op.

---

## What to expect, and what not to

The direction is reliable. The magnitude is yours to find.

| | measured here |
| --- | --- |
| Before any cut | 33,662 |
| After moving one project's operating manual | 27,291 |
| After moving the orchestrator protocol and the map | 19,676 |
| After eight more sections | **17,408** |

**−48% across one day, with no rule deleted.** What remained loading was conduct — the
rules a subagent does use.

**Estimating tokens from characters:** measured at 2.3 and 2.7 characters per token over
Spanish markdown. English prose runs closer to 4. Using 4 on Spanish underestimated the
saving every time, in the same direction.

## Three things that did not work

Recorded so you do not spend the tokens finding out.

- **Reusing an agent instead of starting one.** Same trivial task: a new agent cost
  38,724 and resuming an existing one cost **38,973**. Resuming does not remove its
  context, it adds to it.
- **Removing broken MCP servers.** −816 tokens. Noise.
- **Trying to detect prompt caching with this counter.** Two identical consecutive
  no-ops both returned 33,662. That does not prove there is no cache — it proves
  `subagent_tokens` counts context, not billing, and is blind to it.

## The lever this leaves you

Cutting the rules file has a floor. What does not is the brief.

**One tool call by a subagent measured ~11,400 tokens** — 58% of what starting it costs.
Every `grep` it does not have to run because you gave it the exact path is worth more
than the whole file split.

- Paths with line ranges, commands with their expected output, and the instruction:
  *do not explore; everything is in the listed paths, and if something is missing,
  report it.*
- **Landmarks as it goes:** what it should find at each step, so it knows it is on
  track without searching to confirm. *"There are 8 emitters in that function"*, *"the
  command should exit 0"*, *"if you don't see X there, stop and report it."*
  **A landmark turns exploration into comparison.**

## Caveats

Every number here is one run on one machine, not an average and not a controlled A/B —
MCP servers connected between some measurements and part of a delta may not be the cut.
The counter is Claude Code's own `subagent_tokens`, which measures context; whether it
measures billing is not established. **That is why this repository is a method and not a
benchmark: run it against your own setup.**
