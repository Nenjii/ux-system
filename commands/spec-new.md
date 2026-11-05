---
description: Start Spec-Driven Development — seed the constitution (guardrails) and write the spec.
---
Load `app-spec-kit` and begin the SDD loop for what $ARGUMENTS describes.
1. If no `constitution.md` exists, create one from `assets/constitution.md`, seeded from
   `ux-foundations` (locked decisions) + `DESIGN.md`, with the cross-cutting concerns (encryption,
   idempotency, validation, audit, secrets, high-throughput) as articles. Confirm it with the user.
2. Write the spec (what & why + acceptance criteria, no tech) in `/specs/<feature>/spec.md`; pair
   with `ux-blueprint` for the layout. Ask targeted clarifying questions before planning.
3. Offer to continue to plan → tasks → analyze → implement, and note the quality gate
   (`ux-verify` + `app-check`) must pass before the feature is done.
Use GitHub Spec Kit's tooling if the user wants it; otherwise keep spec/plan/tasks in-repo.
$ARGUMENTS
