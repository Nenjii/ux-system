---
name: ux-usability
description: Make the product easy and forgiving to use — Nielsen's 10 heuristics as a checklist, onboarding and first-run, error prevention and recovery, recognition over recall, keyboard and shortcuts, perceived performance, and i18n basics. Use when reviewing user-friendliness, designing onboarding, improving a confusing flow, preventing user error, or doing a usability pass. The "is this easy to use?" layer over the visual signature. Pairs with ux-foundations, ux-feedback, and app-guardrails.
---

# Usability — user-friendliness

A screen can be on-signature and still hard to use. This is the usability pass: Nielsen's
heuristics turned into concrete checks, plus the patterns that make a product forgiving.

## Nielsen's 10 heuristics (as locked checks)
1. **Visibility of system status** — always show what's happening (loading/saving/synced — ux-feedback); feedback within 400ms.
2. **Match the real world** — labels in the user's language, not DB/jargon; order things the way they think.
3. **User control & freedom** — an obvious way out; **undo beats confirm** (ux-feedback); Esc closes; back doesn't lose work.
4. **Consistency & standards** — the signature enforces this; follow platform conventions (Jakob's Law); same thing looks/acts the same everywhere.
5. **Error prevention** — stop the error before it happens: good defaults, constraints, confirmations only for the irreversible, disable what can't be done yet (but say why).
6. **Recognition over recall** — show options, don't make them remember; recent/suggested; visible labels not just placeholders.
7. **Flexibility & efficiency** — shortcuts and a command palette (⌘K) for power users without hurting novices.
8. **Minimalist design** — every element earns its place; one primary action; hide advanced behind progressive disclosure.
9. **Help users recover from errors** — plain-language errors that say what happened and the next step (microcopy), not codes; a path back (app-guardrails).
10. **Help & documentation** — contextual help where it's needed; empty states that teach; searchable docs for the rest.

## Patterns that make it forgiving
- **Onboarding / first-run:** empty states *are* onboarding (ux-feedback) — one real next step + a ghost preview; one question per screen; progressive disclosure, not a 12-field wall.
- **Perceived performance:** respond within the Doherty 400ms; optimistic UI for reversible actions; skeleton for known shapes; never block on a spinner.
- **Keyboard:** everything reachable and operable by keyboard; visible focus; shortcuts shown next to actions (recognition).
- **Forgiveness:** autosave + undo + soft-delete (ux-feedback + app-data) so mistakes aren't fatal; confirm only the irreversible.
- **Clarity of state:** the user always knows where they are (active nav, breadcrumbs >2 levels), what's selected, and what will happen next.

## Internationalization (basics)
- Don't hardcode strings — externalize for translation; leave room for text to grow ~30%.
- Locale-aware dates, numbers, currency; support RTL if your audience needs it; use the user's timezone (store UTC — ties to app-data).

## Usability pass (checklist)
- [ ] Status always visible; feedback <400ms
- [ ] Labels in the user's language; conventions followed; consistent across the app
- [ ] Errors prevented by defaults/constraints; recovery is plain-language + a next step; undo over confirm
- [ ] Recognition over recall (show, don't make them remember); visible labels not placeholders
- [ ] One primary action; advanced behind progressive disclosure; onboarding via empty states
- [ ] Fully keyboard-operable with visible focus; shortcuts for power users
- [ ] Autosave/undo/soft-delete make mistakes non-fatal
- [ ] Strings externalized; dates/numbers/currency locale-aware; UTC stored; RTL if needed
