---
name: ux-landing-page
description: Build or audit a landing / marketing / home page — the five-section skeleton, hero, cards, visual hierarchy, de-AI tells, and conversion microcopy. Use when building or reviewing a landing page, marketing site, home page, product page, or pricing page, or when a hero or CTA needs to convert. Pairs with ux-foundations for tokens.
---

# Landing pages

Load `ux-foundations` for tokens, grid, and hierarchy. A landing page is a conversion
instrument: a fixed skeleton, one clear message, one repeated CTA, real proof.

## The five-section skeleton (in order)
**Hero → Proof → Problem → Solution → CTA.**
1. **Hero** answers what / who / why in ~3 seconds: headline + subhead + **one** CTA. No carousel (it hides the one message). Name the outcome in the headline ("Close the month in one afternoon"), the audience in the subhead.
2. **Proof right after the hero**, not buried at the bottom: logos, **one** testimonial with a name + role + a result with a unit. People decide trust almost immediately.
3. **Agitate the problem before the solution** — no felt pain, no reason to care. Name the real cost in time, money, frustration.
4. **Solution = outcomes, not features.** Cap at **three** benefits, each framed as a result ("save 10 hours a week").
5. **CTA** — repeat the **exact same** CTA (same color, same copy) top and bottom; repetition converts the scroller who wasn't ready the first time.

## Visual hierarchy (five stacked signals)
Size (primary ≈ **2×** body), one accent color on the one action, contrast (bold heading vs muted body; filled primary vs ghost secondary), whitespace (more room = more importance), weight (heading 800 / body 400 / caption 300). No single signal carries it.

## Cards (the "perfect card")
- Padding **~40px**, radius **~24px** (not cramped 12px / 0).
- Title 600 weight ~38px; body at **~55% opacity** so the title wins.
- Depth: two stacked shadows (tight contact + soft ambient) + a hairline border ~12% (light mode); in dark mode use a lighter surface, not a shadow.
- Hover: lift ~8px + scale ~1.02 + deeper shadow (signals clickable).
- Card hover in a grid: lift + grow shadow over **~200ms ease-out**; reveal actions staggered **~60ms**; scale the **image** to ~1.05 inside an `overflow-hidden` frame; **never scale the whole card** (it shifts neighbors and breaks the grid).

## Microcopy
- Label the **reward**, not the mechanic: "Create my free account", not "Submit".
- Errors become a next step: "That email's taken — want to log in?", not "Invalid input".
- Persistent labels, not placeholders. Write like a colleague — no "operation failed".

## De-AI the hero (five tells → fixes)
1. Gradient adjective headline ("Supercharge your workflow") → plain outcome + audience.
2. Purple background blob → neutral bg, color only on the product screenshot + one button.
3. Two equal side-by-side buttons → one primary + a text link with an arrow (weight ~90/10).
4. "Trusted by 10,000+" over grey logos → one real quote with a measurable result.
5. Three icon-in-circle "Fast / Secure / Easy" cards → one product screenshot with three annotations pointing at real UI.
The rule behind all five: the generated hero **decorates because it has nothing concrete to show** — swap each decoration for the product itself.

## Checklist
- [ ] Sections in order: Hero → Proof → Problem → Solution → CTA
- [ ] Hero: outcome headline + audience subhead + one CTA, no carousel
- [ ] Proof directly under the hero (name + role + result-with-unit)
- [ ] Problem agitated before the solution; benefits as outcomes, max three
- [ ] Same CTA repeated top and bottom (same color + copy)
- [ ] Hierarchy stacks size/accent/contrast/whitespace/weight; one accent on the one action
- [ ] Cards: generous padding, title wins via weight+opacity, hover lift, never scale whole card
- [ ] Microcopy names the reward; errors give a next step; persistent labels
- [ ] None of the five hero AI tells
