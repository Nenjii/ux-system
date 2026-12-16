---
name: ux-craft
description: Remove AI-slop tells and add human craft — the 12 animation principles applied to UI motion, a de-slop technique library (film grain, tinted neutrals, closure, labor illusion, origin-aware popups, optimistic updates, layout stability), and reference catalogs (design-terms glossary, 22 background textures, 20 beautiful-animation moves, the unslop checklist). Use when a screen looks AI-generated/generic and needs polish, when asked to "unslop" / "de-slop" / "make it feel human" / "add craft", or on a final polish pass. The deep version of ux-foundations' de-AI tells. Pairs with ux-web-motion, ux-feedback, and ux-style-directions.
---

# Craft — remove the AI-slop tells, add the human details

An AI-generated UI is usually *competent* and *generic* at the same time: even spacing, default
greys, linear motion, filler badges, no single focus. **Craft is the accumulation of small, named,
deliberate decisions** — each with a reason. This skill is the deep version of the "de-AI tells" in
`ux-foundations`: a vocabulary of the details that read as *human and considered* instead of
*generated*. Run it as a final polish pass, or whenever a screen "looks AI."

> Synthesized from Charles Liu's design-engineering reels, which credit Disney's *The Illusion of
> Life*, Jon Yablonski's *Laws of UX*, Raphael Salaja's userinterface.wiki, and Emil Kowalski.
> Independent; not affiliated. Everything here layers over the TWP signature tokens.

## 1 · The 12 animation principles → UI (Disney, applied to interface motion)
Motion detail lives in `ux-web-motion`; this is the principle set behind it.
| Principle | UI application |
|---|---|
| **Squash & stretch** | elements deform a hair on impact/press, giving weight — don't move rigid blocks |
| **Anticipation** | a tiny wind-up before a big move, so the change is seen coming |
| **Staging** | direct the eye to **one** thing at a time; one focus per moment |
| **Pose to pose** | define the key states; let CSS/spring tween the frames between |
| **Follow through / overlapping** | parts keep moving after the main body stops, then settle (not a hard stop) |
| **Slow in & slow out (easing)** | **ease-out for entrances**, ease-in for exits — never linear/constant speed |
| **Arcs** | move along curves, not straight lines |
| **Secondary action** | a small supporting flourish that backs the main action |
| **Timing** | UI animations **under ~300ms**; dropdowns/menus **150–250ms**; duration sets the feel |
| **Exaggeration** | push feedback a little past realistic so the moment lands |
| **Solid drawing** | give flat things depth and volume (layering, shadow, a sense of 3D) |
| **Appeal** | the sum of every detail done with care — the whole reason for the list |

## 2 · The Laws (quick reference — full set in `ux-foundations`)
Fitts (bigger/closer targets are faster; **hit areas can be larger than they look**) · Hick (fewer
choices = faster) · Miller (~7 items, chunk) · **Doherty (respond < 400ms)** · Postel (accept messy
input, return clean) · Jakob (work like the apps people already know) · **Frequency of use** (the
more often something is used, the *less* it should animate — Emil Kowalski).

## 3 · The de-slop technique library (the details that read as human)
The named moves from the "Removing AI Slop" breakdowns, grouped by where they apply.

**Inputs & forms**
- **Reward early, punish late** — show progress the second they type; hold errors until they're actually done (on blur/submit), so the form doesn't yell mid-thought.
- **Inline validation** — check as they type; a too-common password (`Password1!`) gets caught at once.
- **Chunking** — break suggested passwords / long numbers into small groups (same reason phone numbers have dashes).
- **Closure** — a strength outline that *closes into one full shape* when the password is strong, instead of a "weak/strong" label.
- **Continuity** — monospace the field so each masked dot morphs into its letter in place, rather than characters swapping width.
- **OTP / verification** — auto-advance between digits, accept a pasted code, show an honest "Verifying…" state and a real resend timer.

**Texture & surface**
- **Film grain** — a little noise over gradients kills banding (those ugly stripes) and reads less digital.
- **Materiality** — a texture needs a *reason*: privacy glass over a password field, paper under a receipt. Not decoration.
- **Tinted neutrals** — greys with a hint of colour look *chosen*, not the framework default.
- **Backgrounds against flatness** — see the catalog in §7 (and `ux-style-directions` for the morphisms).

**Feedback & delight**
- **Redundancy gain** — pair channels: every sound matches something on screen, so you see and hear the same beat.
- **Anthropomorphism** — a small character with a reason to react (looks away when you reveal your password).
- **Labor illusion** — show the work behind a result and it's trusted more, even if slower (the Domino's pizza tracker).
- **A human moment** — one genuine, hand-written touch (a real thank-you note), a confetti beat that's *earned* — delight with a reason, used once.
- **Optimistic update** — show the result immediately, sync in the background (the heart fills the instant you tap).

**Structure & motion**
- **Recognition over recall** — offer a few tappable prompts instead of an empty box; picking beats composing from scratch.
- **Origin-aware popups** — a popover grows out of the element you tapped, not the middle of the screen; a citation opens from its little number.
- **Layout stability** — reserve the space for content before it loads (skeleton screens); nothing jumps while the words fill in.
- **Visual hierarchy** — one clear focus; size, weight and contrast rank the screen so the eye knows where to go.
- **Brushing & linking** — hover one thing and everything connected lights up elsewhere (common in data viz, rare in app UI).
- **Human in the loop** — let the AI suggest freely, but have it *ask before it changes the user's stuff*.

## 4 · Design-terms glossary (20 terms you should know)
Use the right word so the decision is checkable, not vibes.
**1 Kerning** (space between specific letter pairs) · **2 Optical centre** (nudge above true centre so
it *looks* centred) · **3 Tabular numbers** (every digit the same width, so figures align) · **4
Layout shift** (content jumping as things load — eliminate it) · **5 Tracking** (uniform letter-spacing
across a run) · **6 Hanging punctuation** (push quotes/bullets into the margin so the text edge stays
straight)* · **7 x-height** (height of lowercase letters; drives apparent size) · **8 Touch target**
(≥44px tap area) · **9 Leading** (line height / vertical rhythm) · **10 Origin-aware animation** (grow
from the tapped element) · **11 OKLCH** (perceptually-even colour space; better ramps than HSL) ·
**12 Widow** (a lone word on the last line of a paragraph) · **13 Safe area** (respect notches/home
indicators) · **14 Stagger** (offset list items as they enter) · **15 Line length** (~60–70 chars for
readability) · **16 Affordance** (a control that looks like what it does) · **17 Combobox** (input +
filtered list) · **18 Interruptible animation** (a running transition can be reversed mid-flight) ·
**19 Progressive disclosure** (reveal complexity only as needed) · **20 Grid snapping** (align to a
baseline/column grid)*.
Plus from the caption: **Orphan** (a lone line stranded at the top of the next column) · **Tinted
neutral** · **Skeleton screen** · **Ease-out** · **Empty state**.
<sub>*Items 6 and 20 were partly obscured in the source reel — confirm the exact term.</sub>

## 5 · The unslop checklist (20 ways to unslop an AI design)
Run top to bottom on any generated screen.
1. **Delete filler badges** — cut "New"/"AI"/"Pro" chips that carry no meaning
2. **Drop redundant labels** — don't name what the icon already says
3. **Replace generic AI phrasing** — swap filler words for real copy*
4. **Mono only where needed** — monospace for code/numbers, not everywhere
5. **Use a design system** — one token set, not ad-hoc values
6. **Show the actual product** — real screenshots, not abstract blobs
7. **Fix the spacing rhythm** — consistent, intentional gaps*
8. **Group with spacing** — proximity over dividers
9. **Make headlines specific** — outcome + audience, not "Welcome"
10. **Emphasize the CTA** — one primary action, unmistakable
11. **Add an accent colour** — one, used with intent
12. **Keep icons consistent** — one family, one weight
13. **Remove embellishments** — no purposeless gradients/shadows
14. **Inner radius = outer − padding** — nested corners stay concentric
15. **Improve text contrast** — meet 4.5:1 / 3:1
16. **Wrap headlines properly** — balance lines; no ugly breaks
17. **Align by eye, not pixels** — optical alignment beats mathematical
18. **Use tabular numbers** — align figures in tables/stats
19. **Add loading states** — skeletons + reserved space, no jump
20. **Animate useful feedback** — motion that confirms, not decorates
<sub>*Items 3 and 7 were partly obscured in the source reel — confirm the exact wording.</sub>

## 6 · 20 beautiful-animation moves (the micro-timing)
Concrete settings behind §1, for everyday UI.
1. Ease-out for entrances · 2. Dropdowns at **150–250ms** · 3. Stagger list rows by **~30ms** · 4.
Scale to **0.97 on press** · 5. Stretch ~**12%** during a drag · 6. Stagger as details settle · 7.
Arcs for object movement · 8. Pulse to confirm success · 9. Ease-out for moves · 10. Start popovers
at **scale 0.95** · 11. Enter *from* the trigger · 12. Exit *to* the trigger · 13. **No bounce** on
everyday UI · 14. Don't tween while held · 15. Make exits **20% shorter** than entrances · 16. Overlap
old & new states · 17. Trails for reveals & colour · 18. Crossfade icons with a touch of blur · 19–20.
*(blocked by the source login wall — confirm the last two.)*

## 7 · Backgrounds against flatness (22-texture catalog)
Pick one with a *reason*; pair with film grain to kill banding. Morphism details in `ux-style-directions`.
Felt texture · Fluted glass · Thermal gradients · Water ripples · Speckled graphite · Single-hue
landscapes · Blueprint grids · Halftone · Grainy gradients · Grass texture · Dithered images · Paper
texture · Contour lines · Cloudy sky · Pixel mosaics · Lens distortion · Spotlight · Square-dot grids ·
Blurred photos · Aurora gradients · Impressionist paintings · ASCII + pixels.

## 8 · Current AI-design trends (catalog — dates fast, use with taste)
A snapshot of what reads as "current," not a mandate. The *principles* above don't rot; these do.
Dithering · ASCII over video · Infinite canvases · Disco logos · Renaissance branding · Monet
backgrounds · Dark gradient heroes · Editorial layouts · Instrument Serif · One italic word · Cream
backgrounds · All-caps eyebrows · Pulsing live dots · Sparkle icons · Liquid Glass · Three icon cards ·
Decorative flowcharts · Emboss headings · Squircles · Balanced text-wrapping.

## The final craft pass (what to actually do)
- [ ] Run the §5 unslop checklist top to bottom
- [ ] Entrances ease-out < 300ms; dropdowns 150–250ms; exits 20% shorter; no bounce on everyday UI (§6)
- [ ] Numbers tabular; fix orphans/widows; one clear visual hierarchy; optical alignment (§4)
- [ ] Inputs: inline validation, reward-early/punish-late, chunked, closure (§3)
- [ ] Loading: skeletons + reserved space — zero layout shift (§3)
- [ ] Replace default greys with tinted neutrals; add film grain over gradients (§3)
- [ ] One background texture with a reason (§7); one earned human moment — nothing decorative
- [ ] Every texture/flourish answers "why is this here?" — if it can't, remove it

## Credits
Charles Liu's design-engineering reels (the "Removing AI Slop" series and the principle/term/texture
lists); Disney's *The Illusion of Life* (the 12 principles); Jon Yablonski's *Laws of UX*
(lawsofux.com, CC BY-NC-ND — laws referenced, prose not reproduced); Raphael Salaja's
userinterface.wiki; Emil Kowalski (frequency of use).
