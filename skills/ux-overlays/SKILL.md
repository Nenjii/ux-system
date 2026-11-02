---
name: ux-overlays
description: Build or audit overlays and layered navigation — modals, bottom sheets, drawers, popovers, tooltips, command palette, and tabs. Use when adding a dialog, modal, sheet, drawer, popover, tooltip, ⌘K command palette, or tab bar, or when deciding which overlay a flow should use. Pairs with ux-foundations for tokens and motion timing.
---

# Overlays & layered navigation

Load `ux-foundations` for tokens and the motion table (entrances 200–300ms, exits ~40% faster,
transitions ~150ms, no overshoot). Shadows are allowed here — overlays are the things that float.

## Which overlay? (modal hierarchy)
Start with one question: **does it block the user?**
- **Modal** — full scrim, centers **one** critical/destructive decision ("Delete account?"). Reserve for things that must be answered first.
- **Bottom sheet** — mobile-first default; slides up, drag handle + snap points, page visible behind so context isn't lost.
- **Drawer** — edge-anchored panel for **navigation**; dims only what it covers, app stays alive behind.
- **Popover** — anchored to its trigger, small (~200px), contextual; lightweight menus/quick actions, never blocking.
Match weight to intent — don't reach for a modal when a popover or sheet would do.

## Bottom sheets
Keep the page visible behind a **scrim**, lock body scroll, offer **snap points** (peek / half / full), and **drag-to-dismiss** (a downward gesture needs no tiny close target). Anchor primary actions within thumb reach.

## Tooltip
- **300ms hover delay** so it doesn't fire on every cursor graze.
- **Arrow** to the trigger (so the reference is unambiguous).
- **Flip** to the opposite side near a viewport edge.
- Dismiss on mouse-leave **+ Esc + blur + outside tap**.
- Cap width **~300px**, one sentence. More than that isn't a tooltip.

## Command palette (⌘K)
- **Fuzzy match** ("stg" → "Settings"), not exact substring.
- **Grouped sections** (Recent / Actions / Pages).
- **Fully keyboard:** arrows move, Enter runs, Esc backs out **one** level.
- **Prefill recent/suggested** — never open to a blank "No results" void.
- Async commands: inline spinner, palette stays open.
- Nested commands drill in with a breadcrumb.

## Tabs
- Active indicator **slides** with a spring (slow-in/fast-out), never teleports; time it to the content fade.
- Overflow **scrolls horizontally** with edge fades (+ chevrons on desktop); **never wrap to a second line**.
- Keyboard: arrows between tabs, Home/End to first/last, Tab exits the group.
- **Focus ring and active state use different colors.**
- Content: fade out → pause **~80ms** → fade in; match panel heights so nothing shifts.
- Mobile: segmented control under 5 tabs, bottom sheet over 5 — never a shrunk desktop bar.

## Checklist
- [ ] Overlay chosen by "does it block?": modal only for critical/destructive
- [ ] Bottom sheet: scrim, locked scroll, snap points, drag-to-dismiss
- [ ] Tooltip: 300ms delay, arrow, flip near edges, all dismiss routes, ~300px one line
- [ ] Palette: fuzzy, grouped, keyboard, prefilled, async inline, nested breadcrumb
- [ ] Tabs: sliding indicator, horizontal overflow scroll, keyboard, focus ≠ active color, fade transition, mobile segmented/sheet
- [ ] Entrances 200–300ms, exits faster, no overshoot, reduced-motion respected
