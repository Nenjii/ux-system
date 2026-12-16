---
name: vision-quest
description: Run a coordinated multi-agent effort — the Marvel-AI "hive" for ux-system, modeled on the Munder Difflin harness. Vision orchestrates a roster of specialist subagents (J.A.R.V.I.S. plan · F.R.I.D.A.Y. build · E.D.I.T.H. verify · Ultron security · Karen research · Baymax review) over a shared blackboard, per-agent mailboxes, and per-agent memory, with single-writer coordination and human approval gates. Use for a multi-step dev/freelance goal that needs planning plus several specialists, not a single quick task. Ships roster.json + hive_init.sh + hive_view.py (the Mind Space view) and the agents/ files.
---

# vision-quest — the Marvel-AI agent hive

A coordinated team for dev + freelance work, modeled on the **Munder Difflin** harness (a GOD orchestrator,
per-agent memory, mailboxes, a shared blackboard, single-writer-per-file) and themed as Marvel AIs.
**Vision** runs the floor; the specialists do the work.

## Roster (see `assets/roster.json`; definitions in `agents/`)
| Agent | Role | Model | Use for |
|---|---|---|---|
| **Vision** | orchestrator | opus | running the whole goal — decompose, assign, reconcile, gate |
| **J.A.R.V.I.S.** | architect | opus | blueprint / spec / constitution / task breakdown (first, on anything non-trivial) |
| **F.R.I.D.A.Y.** | builder | sonnet | implementing screens/components/features/edits from locked decisions |
| **E.D.I.T.H.** | verifier | sonnet | render + axe a11y + signature eye-checks + perf budget |
| **Ultron** | security | opus | adversarial OWASP / app-check pass |
| **Karen** | researcher | sonnet | fan-out search, "best X right now" |
| **Baymax** | reviewer | opus | PR/diff review before merge |

## Setup — `assets/hive_init.sh`
```bash
hive_init.sh --goal "Build the clinic dashboard and harden it"
```
Scaffolds `.vision-quest/` in the project: the shared **blackboard.md**, and a **mailbox/** + **memory/**
file per agent. Idempotent (keeps the blackboard; `--force` resets). **Tested.**

## See the hive — `assets/hive_view.py`
Three views of `.vision-quest/`, self-contained (no deps):
- **The Mind Space** (default) — `assets/mindspace.html`, the isometric house floating in a starfield.
  Agents work at their desk or in a room that fits the task (research in the Cinema, writing at the
  kitchen table, planning by the fire), walk reports over to Vision, and live their lives in between:
  talks, family scenes, movie night, a lawn drill, the pickleball court. Gemini and GPT stay at the
  guest console. A `Token budget: NN%` line on the blackboard (or `--heat NN`) sets the core chip;
  85% or more sets off the overheat scene.
- **The House of Vision** (`--view office`) — the earlier pixel-art office: themed rooms (the library,
  Ultron's Den with a wall of CRT TVs, a pickleball court, the lounge), characters that type at their
  desk when busy and watch TV, play or read when idle. Habbo / Habblaud / Vision-Quest style.
- **Ops floor** (`--view dash`) — a dark control-room dashboard: each agent at a station with status,
  current task, last message, and a memory meter, plus objective, threads, and approval gates.
```bash
python hive_view.py                 # write hive.html — the Mind Space
python hive_view.py --view office   # the pixel office instead
python hive_view.py --view dash     # the dashboard instead
python hive_view.py --serve 8777    # LIVE at http://localhost:8777 — the page polls the hive every 3 s
python hive_view.py --json          # print the state the pages are drawn from
```
Run `--serve` in a second terminal during a `/vision-quest` run and watch the floor come alive. **Tested.**
- **What it reads:** `blackboard.md` (objective, decisions, open threads, approval gates, and the
  "Who's doing what" lines; anything other than `idle` counts as working), each `mailbox/<slug>.md`
  (the newest line becomes that agent's last message), each `memory/<slug>.md` (note count), and the
  roster (`<root>/roster.json`, else the one beside the script). A roster entry with `"guest": true`
  and a `"cli"` name shows as connected when that CLI is on PATH. Read-only: it never writes the hive.
- The Mind Space page also opens on its own (off duty). `hive_view.py` only swaps in its `STATE` and
  `LIVE` lines; tasks typed in the page's task box are for show and aren't written back.

## Coordination model (the Munder Difflin patterns)
- **Blackboard** (`.vision-quest/blackboard.md`) — the one source of truth: objective, plan, decisions,
  who's-doing-what, open threads, pending approval gates. **Single writer: only Vision edits it.**
- **Mailboxes** (`.vision-quest/mailbox/<slug>.md`) — Vision writes an assignment in; the agent appends its
  report back. One file per agent, that agent + Vision only.
- **Memory** (`.vision-quest/memory/<slug>.md`) — each agent's durable, project-specific knowledge, carried
  across tasks. The agent owns its own.
- **Single-writer-per-file** — no two writers on one file, so there are no clobbered edits. **No agent
  touches git**; they write plain files and the human commits (mirrors the harness).

## The loop (Vision)
1. **Orient** — read the blackboard (or `hive_init.sh` to create it from the goal).
2. **Plan** — delegate to **J.A.R.V.I.S.** first for a non-trivial goal; fold the plan into the blackboard.
3. **Assign** — for each task: write it to that agent's mailbox, note it on the blackboard, then **delegate
   via the Task/Agent tool** to the agent (it reads its inbox + memory, works, returns a short report).
4. **Reconcile** — read the report, update the blackboard (decisions, status, new threads). Vision resolves
   conflicts — it doesn't just append.
5. **Gate** — before anything irreversible or costly (deploy, delete, publish, spend), stop and get the
   human's explicit go, naming the action. No agent self-approves.
6. **Iterate** to done, then give the human a tight summary: shipped / open / next.

## Token strategy
Opus for architecture, security, and review (hard reasoning, done once); Sonnet for building and most
verification/research; Haiku-swap the mechanical, high-volume ones. The main thread stays lean — the
specialists' screenshots, greps, and search dumps stay in *their* context; only short reports return.

## How to run it
- `/vision-quest <goal>` — kick off an orchestrated run (the main thread acts as Vision via this skill).
- Or invoke a single agent directly (e.g. "have Ultron audit `src/`") for a one-off specialist pass.

## Honest limits (what this is, and isn't)
- This is **not** a 24/7 autonomous swarm of long-running processes like the Munder Difflin desktop app.
  Claude Code subagents are invoked on demand and **can't spawn further subagents**, so **Vision runs in the
  main thread** (this skill is its playbook) and delegates to the specialists; the `vision` agent file is for
  handing off a self-contained planning/coordination chunk.
- The blackboard / mailboxes / memory are a **file convention persisted between delegations**, not live
  message-passing between concurrently running agents. It gives you the harness's *structure* (orchestration,
  memory, hand-offs, single-writer) within how Claude Code actually runs.
- Approval gates are real guardrails — keep irreversible actions behind the human.

## Checklist
- [ ] `.vision-quest/` scaffolded with the goal on the blackboard
- [ ] `hive_view.py` run (or `--serve` left open) so the human can watch the floor
- [ ] J.A.R.V.I.S. planned before building (non-trivial goals)
- [ ] Each task assigned via mailbox + delegated to the right specialist by role/model
- [ ] Vision reconciled the blackboard after each report (single-writer kept)
- [ ] Irreversible/costly steps held behind an approval gate
- [ ] Final summary to the human: shipped / open / next

## Notes
Roster: `assets/roster.json`. Scaffolder: `assets/hive_init.sh`. Viewer: `assets/hive_view.py` + `assets/mindspace.html`. Agents: the plugin's `agents/` dir.
The specialists use the ux-system skills (ux-foundations, app-*, ux-verify, av-*, cinetic, …) as their tools.
