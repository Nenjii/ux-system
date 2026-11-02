---
name: ux-blueprint
description: Map the skeletal block layout of a site or app BEFORE building — the low-fidelity wireframe of regions (nav/sidebar, hero/hook, body sections, CTA, footer), the site map of pages, and the content to collect for each block — then get the client to sign off on structure before any design. Use at the start of a client project, when planning a new page or app layout, or whenever you need a blueprint / wireframe / information architecture the client approves. The step between the Design Read and Build. Ships a reusable wireframe.html.
---

# Blueprint — the skeletal block map (before you build)

Agree the skeleton with the client first. A labeled block map is cheap to change; a built,
designed page is expensive. The blueprint is **low-fidelity on purpose** — grey boxes and labels,
no color or real copy — so the client reacts to **structure and content**, not aesthetics, and
signs off before you invest in design. Ship `assets/wireframe.html` (labeled grey-box skeletons
for a landing page and an app shell) as the thing you show them.

## Where it sits
Design Read → **Blueprint (this)** → Tokens → Build. Do it for every client project; skip only for
a small change to an existing page.

## 1. Site map (which pages)
List the pages and how they connect — e.g. Home, Features, Pricing, About, Contact, plus app
pages (Dashboard, List, Detail, Settings, Auth). Mark the primary user path. Keep it small: every
page is work, so cut what the goal doesn't need (Hick's Law).

## 2. Page skeletons (the blocks, per page)
Pick the skeleton that fits, label each region, note what goes in it. Common ones:

- **Marketing / landing** (ties to `ux-landing-page`):
  `Header/nav → Hero (the hook) → Proof → Problem → Solution/Features → (secondary CTA) → FAQ → Footer`
- **App shell** (a tool/dashboard):
  `Topbar (brand · search ⌘K · account) + Left sidebar (primary nav) → Content area → (optional right panel/detail)`; mobile = bottom tabs + stacked content.
- **Dashboard page:** `Page header (title + one primary action) → KPI row (one primary + three secondary) → main chart/table → secondary widgets`.
- **List + detail:** `Filters/search bar → table/list → row → detail drawer or page` (ties to `ux-data-table`).
- **Auth:** `Minimal header → centered card (form) → one primary action → secondary link`.
- **Settings:** `Section nav → grouped forms → danger zone last` (ties to `ux-forms` + `ux-feedback`).

Label each block with its **job** (e.g. "HERO — the one outcome + who it's for + one CTA"), not a guess at its look.

## 3. Per-block content intake (what to collect from the client)
For each block, write exactly what you need so the client can fill it. Anything they don't supply
is a **gap you flag now**, not a placeholder you invent later.
- **Header/nav:** logo, nav labels + links, one primary action.
- **Hero / hook:** headline (the outcome), subhead (who it's for), one CTA (text + link), hero image/screenshot.
- **Proof:** logos, or one testimonial (name, role, result), or one hard number.
- **Body / features:** three benefits as outcomes, each a short line + optional image.
- **CTA:** the exact same CTA repeated (text + link).
- **Footer:** links, contact, socials, legal.
- **App pages:** the real data fields, user roles, and actions per screen (feeds `app-data` / `app-validation`).

## 4. Low-fi wireframe + sign-off
Show the skeleton as labeled grey boxes (`assets/wireframe.html`), walk the client through it,
confirm the blocks and the content list, and get a **yes before Tokens/Build**. Keep it grey —
if you show color, they critique color. Record the approved structure in `DESIGN.md`.

## Why this matters (say it to the client)
"We lock the layout and the content list first, in grey boxes, so changes are free. Once you
approve this skeleton, I pour the design and your real content into it — and it comes out in the
signature, consistent and tested." Prevents the expensive late rebuild.

## Checklist
- [ ] Site map listed; primary path marked; nothing planned that the goal doesn't need
- [ ] Each page has a labeled block skeleton from a known pattern, each block labeled by its job
- [ ] Per-block content intake written; gaps flagged to the client (no invented placeholders)
- [ ] Low-fi wireframe shown (structure, not design); client signed off
- [ ] Approved skeleton recorded in DESIGN.md before Build
