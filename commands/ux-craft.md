---
description: Polish a screen — strip the AI-slop tells and add the human craft details.
---
Load `ux-craft` and run a craft pass on $ARGUMENTS (a screen, component, or the current build).
Apply the unslop checklist: delete filler badges/redundant labels, swap default greys for tinted
neutrals, add film grain over gradients, ease-out entrances < 300ms (dropdowns 150–250ms), tabular
numbers, fix orphans, one clear visual hierarchy, inline validation + reward-early/punish-late on
inputs, skeleton screens with reserved space (no layout shift), origin-aware popups, optimistic
updates, and exactly one earned human moment. Every texture/flourish must answer "why is this here?"
Report findings as `rule — where — the fix`, ranked, then a one-line verdict. Pairs with `ux-verify`.
$ARGUMENTS
