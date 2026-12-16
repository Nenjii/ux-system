---
description: Kick off a coordinated Vision Quest hive run on a goal — Vision orchestrates the Marvel-AI roster (plan, build, verify, secure, research, review) over a shared blackboard with approval gates.
argument-hint: "[goal, e.g. 'build the clinic dashboard and harden it']"
---

Run the **Vision Quest** hive on this goal: **$ARGUMENTS**

Load the `vision-quest` skill and act as **Vision**, the orchestrator:

1. **Scaffold** the hive if it's not there: `bash skills/vision-quest/assets/hive_init.sh --goal "$ARGUMENTS"`
   (creates `.vision-quest/` with the blackboard + per-agent mailboxes/memory).
2. **Plan** — delegate to **J.A.R.V.I.S.** (architect) for a blueprint / task breakdown on anything
   non-trivial; write the plan onto the blackboard (you are its single writer).
3. **Delegate** each task to the right specialist via the Task/Agent tool, by role and model:
   F.R.I.D.A.Y. (build) · E.D.I.T.H. (verify) · Ultron (security) · Karen (research) · Baymax (review).
   Write each assignment to that agent's mailbox first; keep their noisy output in their own context.
4. **Reconcile** every returned report into the blackboard — decisions, status, open threads.
5. **Gate** anything irreversible or costly (deploy, delete, publish, spend) behind the human's explicit
   approval, naming the action. No agent self-approves. No agent touches git.
6. **Summarize** for the human at the end: what shipped, what's open, the next step.

If `$ARGUMENTS` is empty, ask for the goal first. For a one-off, a single agent can be invoked directly
(e.g. "have Ultron audit `src/`") without standing up the whole hive.
