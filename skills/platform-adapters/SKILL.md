---
name: platform-adapters
description: Carry the signature onto hosted or no/low-code platforms you don't fully control — Shopify, Webflow, Squarespace, Wix, Ghost, Framer, Bubble, and similar — by injecting tokens and components through each platform's extension point, and knowing how much of the signature each can realistically hold. Use when a client's site lives on one of these platforms rather than a stack you own. For WordPress use platform-wordpress. Pairs with ux-foundations for the tokens.
---

# Platform adapters — signature where you don't own the stack

Clients often arrive on a hosted platform. You can't rebuild their stack, but you can still carry
the signature through each platform's extension point — custom CSS, a theme language, a code
embed, or code components. The method is always the same; only the injection point and the ceiling
change. Load `ux-foundations`; this skill is where the tokens go per platform.

## The universal method
1. **Inject the tokens:** get `signature.css` (the `--twp-*` variables) into the platform's custom-CSS / head-code slot. Every platform has one, even if limited.
2. **Map platform classes to tokens:** restyle the platform's generated markup with your variables (`color: var(--twp-text-1)`, `border: 1px solid var(--twp-border)`, radius/space from the scale).
3. **Rebuild the few components you can control** (buttons, cards, nav) in the signature; accept the platform's defaults where you can't.
4. **Hold the a11y floor and the de-AI tells** regardless of platform.
5. **Know the ceiling** (below) and set client expectations — some platforms only allow a partial signature.

## Per platform (injection point + ceiling)
| Platform | Inject via | Ceiling / notes |
|---|---|---|
| **Shopify** | Liquid theme (edit/duplicate a theme), `theme.css`/sections, theme settings; apps for more | **High** — you own the theme code (Liquid + CSS/JS); full signature possible. Checkout is locked except on Plus. |
| **Webflow** | Custom code embed (head/before-body), classes in the Designer, CSS variables | **High** — set `--twp-*` as global variables, style classes to them; near-full signature. Some interactions via Webflow's own animation. |
| **Ghost** | Handlebars theme (`.hbs`) + `assets/`; or Code Injection (site header) for lighter work | **High** for a custom theme (full control); **medium** via code injection only. Great for content/blog sites. |
| **Framer** | Code components (React) + the design canvas; custom CSS | **High** — real React code components let you ship signature components; design-tool ergonomics. |
| **Squarespace** | Custom CSS (built-in editor) + Code Injection (header); Code Blocks per page | **Medium** — restyle with CSS variables + target their classes; structure is fixed, so it's a reskin not a rebuild. |
| **Wix** | Limited custom CSS (newer editors) + Velo (its JS) for logic; embeds | **Low–medium** — most constrained; expect a partial signature (colors, type, spacing) not full component control. |
| **Bubble** | Style variables + custom CSS via an HTML element; plugins | **Medium** — set its style variables to the signature values; custom CSS is possible but fiddly. |
| **Notion/Super/Potion** (site-from-Notion) | the wrapper's custom CSS | **Low–medium** — token-level theming only. |

## What to do first on any platform
- Find the **head/custom-CSS slot**, paste `:root { --twp-*: … }` (from `signature.css`), confirm it loads.
- Restyle in this order: **color → type → spacing → radius/borders → buttons → cards → nav** — the highest-impact signature signals first.
- If the platform exposes **its own design variables** (Webflow, Bubble, Shopify settings, Squarespace design panel), set *those* to the signature values so native components inherit it — cleaner than overriding with `!important`.
- Test on mobile and run the a11y checks; hosted platforms often ship low-contrast defaults.

## Set the expectation (honesty)
Tell the client the ceiling up front: Shopify/Webflow/Ghost/Framer → "fully in your signature";
Squarespace/Wix/Bubble → "signature colors, type, and spacing, within the platform's structure."
Don't promise a pixel-perfect rebuild on a platform that can't do it.

## Checklist
- [ ] Found the platform's CSS/head injection point; `signature.css` variables load
- [ ] Platform's own design variables set to the signature where available (not just overrides)
- [ ] Restyled color→type→spacing→radius→buttons→cards→nav in the signature
- [ ] a11y floor held; low-contrast platform defaults fixed; mobile checked
- [ ] Ceiling communicated to the client; full vs partial signature set honestly
