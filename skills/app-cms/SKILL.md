---
name: app-cms
description: Add content management when a system needs it — decide whether a CMS is warranted, pick headless vs traditional vs framework-native, model content, and wire roles, draft/publish/preview, media, versioning, and i18n. Use when a project needs editable content, an admin panel, a blog/pages, or non-developers managing data (LMS content, documents, catalogs, marketing pages). Locks the CMS decision per stack. Pairs with app-data (storage), app-security (roles/permissions), and ux-components (the admin UI).
---

# Content management (CMS)

Not every system needs a CMS — but when non-developers must create or edit content, bolting it on
late is painful. This skill decides *whether* you need one, *which kind*, and how to wire it so it
inherits the signature and the engineering defaults (validation, security, data).

## First: do you even need a CMS?
| Situation | Answer |
|---|---|
| Content changes rarely, devs edit it | **No CMS** — content in code/markdown/JSON, deploy to change |
| A few editable pages / a blog | **Light** — a git/flat-file CMS or a few DB-backed editable records + an admin screen |
| Non-devs manage lots of structured content (catalog, courses, documents) | **Yes** — a real CMS / admin |
| It's mostly an app with some editable bits | **Framework-native admin** over a separate CMS (keep one stack) |
Don't add a CMS for content that never changes, and don't hand-roll one when the framework has an admin.

## Locked decisions — which CMS (the algorithm)
| Your stack / need | Pick | Why |
|---|---|---|
| **Laravel** app needs an admin over existing models | **Filament** (admin panel on your Eloquent models) | stays in Laravel, no second system, fast CRUD/admin UI |
| **Laravel** content-site / editor-driven | **Statamic** (Laravel-native, flat-file or DB) | git-friendly, Laravel under the hood |
| **Next/React** app, code-first, TypeScript, self-host, full ownership | **Payload** (Node/TS, now Next-native) | type-safe, local API, you own the backend code |
| **Any** frontend, want a big plugin ecosystem + auto REST/GraphQL | **Strapi** (Node, self-host or cloud) | mature, pluggable, fast to stand up |
| Wrapping **existing SQL** data for editors, field-level access, realtime | **Directus** (database-first) | points at your DB without migration; great for legacy/PostGIS data |
| Structured content as a service, great editing UX, hosted | **Sanity** (hosted, GROQ) | polished editor, real-time, if hosted is acceptable |
| Static site / docs / blog, devs own it | **git-based / flat-file** (Markdown + a static generator) or framework content collections | simplest, version-controlled, no DB |
| **FastAPI** app needs admin | a framework admin (e.g. **SQLAdmin**/**Starlette-Admin**) or front it with **Directus**/**Strapi** over the same Postgres | Python has no dominant CMS — admin-over-models or a headless CMS on the shared DB |

Default leanings for the owner's stacks: **Laravel → Filament** (app admin) or **Statamic**
(content site); **Next → Payload**; **legacy/PostGIS data → Directus**. Prefer **open-source,
self-hostable** (data ownership — fits the security posture) unless a client wants hosted.

## Model the content (before building screens)
- **Content types** = your nouns (Page, Post, Course, Document, Product). Define fields with types + validation (ties to `app-validation`): text, rich text, number, date, media, relation, enum, geo.
- **Relationships** explicit (a Course *has many* Lessons); reuse components/blocks for repeatable layouts.
- **Single vs collection** (one "Homepage" vs many "Posts"); **global** settings separate from content.
- Keep the model in migrations/schema (`app-data`) — the CMS is an editing layer over real tables, not a mystery store.

## The capabilities a real CMS needs
| Capability | Decision |
|---|---|
| **Roles & permissions** | author / editor / admin, least-privilege, per-type and per-action; enforced server-side (`app-security`) — never trust the client |
| **Draft → review → publish** | content has a status; drafts aren't public; scheduled publish where useful |
| **Preview** | editors see unpublished content as it will render before publishing |
| **Versioning / history** | revisions with who-changed-what and rollback (pairs with soft-delete in `app-data`) |
| **Media library** | validated uploads (content-type + size, `app-validation`), stored outside webroot, responsive/optimized, alt text required (a11y) |
| **i18n** | locale per content item if multilingual (ties to `ux-usability`) |
| **Validation** | required fields, formats, relations enforced at save (`app-validation`) |
| **Audit** | who published/edited/deleted, logged (`app-security`) |
| **Editing UX** | autosave + undo (`ux-feedback`), inline editing, clear field labels (`ux-forms`) — the admin is a product too |

## Wire it to the signature
The admin/editor UI is still your UI: style it with the tokens where the CMS allows (Filament,
Strapi, Payload all theme), or at least keep the *public* rendered output fully on-signature
(`ux-foundations` + components). Editors deserve the same usability floor (`ux-usability`).

## For the owner's projects (examples)
- **EduPenTest (LMS, Laravel)** → Filament for admin over courses/labs/users; content types for modules/lessons; roles for instructor/student; draft/publish for lab content.
- **MSIT thesis doc-tracking** → mostly an app, so a framework admin (Filament) for the reference/lookup data rather than a full CMS; the documents themselves are records (`app-data`), not CMS pages.

## Checklist
- [ ] Confirmed a CMS is actually warranted (not static content, not a hand-rolled admin)
- [ ] CMS chosen by stack/need from the table; open-source/self-host unless client wants hosted
- [ ] Content types + fields + relations modeled, backed by real migrations/schema
- [ ] Roles & permissions least-privilege, enforced server-side; audit trail on
- [ ] Draft/publish + preview + versioning/rollback in place
- [ ] Media validated, stored safely, optimized, alt-text required
- [ ] i18n where needed; editing UX has autosave/undo and clear labels
- [ ] Admin themed to the signature where possible; public output fully on-signature
