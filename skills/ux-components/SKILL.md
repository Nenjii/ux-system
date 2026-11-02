---
name: ux-components
description: The base UI kit in the signature — buttons, nav (sidebar/topbar/bottom tabs), cards, badges/chips, avatars, breadcrumbs, pagination, accordions, and icons — each with all states, keyboard, and a11y, built from the ux-foundations tokens. Use when building or styling any of these primitives, assembling a component library, or establishing the building blocks of a UI. For complex components see the dedicated skills (ux-forms, ux-overlays, ux-data-table, ux-feedback). Pairs with ux-foundations.
---

# Base UI kit

The primitives every screen is made of, in the signature. Build from `ux-foundations` tokens —
never hardcode a value. For the code, style **shadcn/Radix** to the tokens (or hand-build); this
skill is the *decisions and states*, so every instance is consistent. One kit, reused — that
consistency is what makes the work read as yours.

Rule for every component here: design **all states** (default, hover, focus-visible, active,
disabled, loading where it applies), make it **keyboard-operable**, give it a **visible focus
ring** (≠ its active color), and keep to the two UI weights.

## Buttons
- Variants: **primary** (accent fill, `accent-ink` text), **secondary** (surface + 1px border), **ghost** (text only), **danger** (red, destruction only). One **primary per view** (Von Restorff).
- Padding horizontal ≈ 2× vertical; radius `input` (8); ≥44px tap target on touch.
- **Loading = spinner in place, keeps focus** (busy ≠ disabled — see ux-feedback). Disabled = greyscale + not-allowed, with a reason if non-obvious.
- Icon+label: lower the icon's contrast so it doesn't out-weigh the text.

## Navigation
- **Desktop = persistent sidebar** (5+ sections); **mobile = bottom tabs** (3–5); a topbar for global actions/search. Never a hamburger for primary nav.
- Active item = accent + a surface-value change (not color alone); current page marked `aria-current`.
- Sidebar: group with labels, collapse secondary groups, keyboard-navigable.

## Cards
Follow the perfect-card rules (see ux-landing-page): generous padding, title wins via weight +
opacity, depth from surface value + 1px/8% border (no shadow in dark), hover lift ~8px — never
scale the whole card.

## Badges / chips / tags
Status = **icon + grey text**, not a rainbow of colored pills (accent is a budget). Bounded width;
counts cap at `99+`. Filter chips have their own 3-state system (ux-data-table).

## Avatars
Image with an **initials fallback** (never a broken image); circular; stack with a `+N` overflow;
consistent sizes from the space scale.

## Breadcrumbs
Only when hierarchy is **deeper than 2 levels**; last item is the current page (not a link);
truncate the middle on small screens, keep first + last.

## Pagination
Don't break when one row is added — show a stable range ("1–20 of 247"); keyboard-operable;
prefer keyset/seek for large sets (ties to app-data). Numbered for shallow, load-more/infinite for feeds (and remember scroll — ux-feedback).

## Accordion / disclosure
Glide open (~150ms), never jump; one open rule (single vs multi) applied consistently; chevron
rotates; content height animates; keyboard (Enter/Space toggles, arrows move).

## Icons
24px grid (16px dense), single 2px stroke across the set, optical sizing (circular icons 5–8%
larger), fixed bounding box, fill-vs-outline chosen once for the whole set.

## Checklist
- [ ] Every primitive: all states, keyboard, visible focus ≠ active color, token-driven, ≤2 weights
- [ ] One primary button per view; danger variant for destruction only; busy ≠ disabled
- [ ] Nav: sidebar (desktop) + bottom tabs (mobile); active = accent + value + aria-current
- [ ] Badges = icon + grey; counts cap 99+; avatars have initials fallback
- [ ] Breadcrumbs only >2 levels; pagination stable + keyset for big data
- [ ] Accordion glides; icons on a 24px grid, 2px stroke, one fill/outline choice
