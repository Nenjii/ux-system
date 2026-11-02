---
name: ux-data-table
description: Build or audit data tables and the data-browsing UI around them — sortable/dense tables, row selection and bulk actions, filter chips, and search. Use when building a table, list, grid of records, admin view, data browser, or results page, or any time rows need sorting, selecting, filtering, or searching. Pairs with ux-foundations for the shared tokens.
---

# Data tables & browsing

Load `ux-foundations` for tokens (13px text, 32px rows, 1px/8% border, one accent, tabular
numbers). This skill covers the table itself and the controls around it. Build idle first,
then every state. Below 640px a table becomes stacked cards (row → label/value card, keep the
primary action).

## Table — six decisions
A table is six decisions, not a grid of divs:
1. **Sort is tri-state:** asc → desc → back to original (a binary flip loses natural order forever).
2. **Tabular figures, right-aligned** numeric columns; labels/ids left; center nothing.
3. **Sticky header** on vertical scroll + **frozen first column** on horizontal, each with a subtle shadow.
4. **Density as a token:** one control switching row heights **36 / 48 / 60px**. Zebra at comfortable spacing; collapse to a hairline when compact. Equal row heights.
5. **Whole row is the selection target** (full tint + accent left bar + checkbox), not a tiny checkbox.
6. **Select-all morphs** empty → indeterminate dash → checked.
Scale: paginate or virtualize; add row actions on hover (desktop) or always-visible (touch).

## Bulk actions / selection
- Header checkbox has **three states**; the partial dash resolves to **select-all**, never to clear.
- **Name the number:** "Select all 247 matching", not a bare "all".
- Keep the count **honest and live** as filters change (247 → 96).
- **Selection is application state, not the DOM** — shift-click picks a range; the selected ids survive paging and filtering.
- Destructive bulk action: skip the confirm modal — **echo the count**, act immediately, offer a **10s undo** with a draining countdown ring.

## Filter chips
- Three visual states: **idle** (surface + border), **active** (filled + check), **disabled** (dimmed, no results behind it). If active looks like idle, the filter reads as broken.
- **OR within a group** (widens), **AND across groups** (narrows).
- Update the result count on the **same frame** as the tap, or users tap twice.
- One **clear-all** reset paired with a live count.
- Overflow = **one horizontal scrolling row** with a right-edge fade; never a multi-row wall.
- Pin active filters in a sticky summary bar.

## Search
- Descriptive placeholder: "Search by name, SKU, or brand", not bare "Search".
- Load **recent searches on focus** (one tap refills).
- Autocomplete ranked by **popularity, not alphabet**, with category badges; three sharp beats ten noisy.
- Fully keyboard: arrows move, Enter selects, Esc closes; visible focus throughout.
- **Zero results is a recovery path**, not a dead end: popular searches, category jumps, alternate spellings.

## Checklist
- [ ] Sort tri-state; tabular right-aligned numbers; sticky header + frozen first column
- [ ] Density token 36/48/60px; equal row heights; whole row selectable
- [ ] Select-all three-state (empty/dash/checked); selection is state and survives paging
- [ ] Bulk destructive = echo count + 10s undo, no modal
- [ ] Filter chips: 3 states, live count same-frame, clear-all, single scrolling row
- [ ] Search: descriptive placeholder, recent-on-focus, popularity ranking, keyboard, zero-result recovery
- [ ] <640px: rows become label/value cards keeping the primary action
