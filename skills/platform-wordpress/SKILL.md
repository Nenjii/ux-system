---
name: platform-wordpress
description: Deliver the signature on WordPress — a signature plugin and/or child theme that carries the tokens via theme.json, block styles, patterns, and enqueued CSS, plus WordPress-specific security and a safe build/package/install flow. Use when building or restyling a WordPress site, theme, or plugin, adding Gutenberg blocks/patterns, or making a WP build match the owner's design. Ships a ready theme.json mirroring the signature tokens. Pairs with ux-foundations, app-security (WP hardening), and app-cms.
---

# WordPress — signature on a platform you build on

WordPress is a platform you build *on top of*, not a stack you own end to end. The signature is
carried the way it was for Arthaus: a **custom plugin and/or child theme** that injects your
tokens and components, so the site is unmistakably yours while staying maintainable and
update-safe. Load `ux-foundations` for the tokens; this skill is how they land in WP.

## Pick the delivery vehicle (the decision)
| You want | Use |
|---|---|
| Design tokens + global styles the editor itself uses | **`theme.json`** in a **child theme** (block theme) — the modern token mechanism |
| Reusable, portable signature logic/blocks/shortcodes that survive a theme switch | a **signature plugin** (the Arthaus move) — ships blocks, patterns, styles, post types |
| A quick restyle of an existing theme | child theme `style.css` + enqueued `signature.css` (+ theme.json if block theme) |
| Both (recommended for a signature system) | child theme = look (theme.json + CSS); plugin = behavior/blocks/content types — so the look can change themes but the functionality persists |
Never edit a parent theme or core directly — **always a child theme / plugin**, so updates don't wipe your work.

## Tokens via theme.json (ships in `assets/theme.json`)
Modern WordPress (block themes) reads `theme.json`. Tokens under `settings.custom` become CSS
variables `--wp--custom--<keys joined by -->` (e.g. `var(--wp--custom--accent)`), usable in block
CSS and custom CSS alike. The shipped `theme.json` mirrors `signature.css` — canvas, surfaces,
ink, accent, radius, spacing, type, motion — and sets the color palette the editor offers (so
editors can only pick signature colors) and default element styles (links/buttons/headings).
Drop it in the child theme root; edit values once to rebrand.

- **Classic (non-block) theme?** theme.json has limited effect — enqueue `signature.css` and set the palette in `add_theme_support`/`editor-color-palette` instead, and style with the CSS variables.
- Keep editor and front-end in sync: enqueue the same token CSS in both (`enqueue_block_assets`).
- **Fonts:** theme.json names the fonts but WP won't load them by itself — register them in the **Font Library** (WP 6.5+) or add `@font-face` / `wp_enqueue_style` for a self-hosted or Google-hosted face. The system-ui fallbacks mean nothing breaks if you skip it, but the signature won't look right without the real fonts.

## The signature plugin (the Arthaus pattern)
A small plugin that makes the site yours regardless of theme:
- **Enqueue** `signature.css` (and any JS) on front end and editor — `wp_enqueue_style` / `enqueue_block_assets`, versioned for cache-busting.
- **Register block styles** (`register_block_style`) and **block variations** so core blocks (button, group, columns) get signature looks editors can select.
- **Register patterns** (`register_block_pattern`) — prebuilt signature sections (hero, pricing, CTA — mirror `ux-landing-page`) editors drop in.
- **Custom post types / taxonomies / blocks** for the client's content (ties to `app-cms`).
- Optionally **restrict** the editor to signature choices (lock down random colors/fonts) so the brand holds.

## WordPress security (do not skip — ties to app-security)
WP is the most-attacked CMS; harden every time:
- **Escape on output** (`esc_html`, `esc_attr`, `esc_url`), **sanitize on input** (`sanitize_text_field`, etc.) — the WP form of validate+encode.
- **Nonces** on every form/action (`wp_nonce_field` / `check_admin_referer`) — CSRF defense.
- **Capability checks** (`current_user_can`) before any privileged action — authorization.
- **`$wpdb->prepare()`** for any custom SQL — never concatenate (SQLi).
- Keep **core, themes, plugins updated**; remove unused plugins (biggest real-world risk); use few, trusted plugins.
- Lock down: disable file editing (`DISALLOW_FILE_EDIT`), limit login attempts, strong admin auth/2FA, least-privilege roles, secrets in `wp-config`/env not code, HTTPS + security headers.
- Uploads: rely on WP's handling but validate type/size; don't allow executable uploads.

## Performance & usability
Minimize plugins (each is weight + attack surface); optimize images (WP handles responsive srcset —
feed it good originals); cache (a caching plugin or host cache) + a CDN; lazy-load below the fold.
Keep the editing experience clean for the client (patterns + locked styles = they can't break the
brand) — the `ux-usability` floor applies to the admin too.

## Build / package / serve (differs from an app)
There's no `npm run build && deploy to Vercel`. Instead:
1. Develop the child theme / plugin locally (Local, wp-env, or a staging site).
2. **Package**: zip the theme folder and/or the plugin folder (each with its header: theme `style.css` header, plugin main-file header).
3. **Install**: upload via wp-admin (Appearance→Themes / Plugins→Add New→Upload) or copy to `wp-content/`; activate.
4. Verify on the live site (`ux-verify` can still render + a11y-check the public URL).
5. Record what shipped in `DESIGN.md`. Let the client/host handle credentials; never put WP admin or DB secrets in files.

## Checklist
- [ ] Work in a **child theme / plugin only** — never parent theme or core
- [ ] Tokens in `theme.json` (`settings.custom` → `--wp--custom--*`); palette locked to signature; same CSS enqueued in editor + front end
- [ ] Signature plugin carries blocks/patterns/post-types so the look + behavior survive a theme switch
- [ ] Security: escape output, sanitize input, nonces on actions, capability checks, `$wpdb->prepare`, updates current, few trusted plugins, file-edit disabled, secrets out of code
- [ ] Few plugins, images optimized, caching + CDN, below-fold lazy-loaded
- [ ] Editor locked to signature choices; client can't break the brand; admin is usable
- [ ] Packaged as theme/plugin zip, installed + activated, verified on the live URL, recorded in DESIGN.md
