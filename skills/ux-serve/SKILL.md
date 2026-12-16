---
name: ux-serve
description: Build and ship the finished UI — detect the stack, produce a production build, preview it locally, and deploy to the target in DESIGN.md (Vercel, Netlify, a static host, or a VPS). Use when the user wants to build, run, preview, publish, deploy, or serve the site/app, or at the end of the Design → Build → Verify → Serve lifecycle. Run ux-verify first; never ship an unverified build.
---

# Serve (ship it)

The last phase. Verify first (`ux-verify`) — never ship a build that hasn't been rendered and
a11y-checked (and perf-budgeted where it matters). Then build, preview, and deploy to the target
recorded in `DESIGN.md`. Before a feature counts as shipped, it must also be **watchable and
revertible** (`app-observability`): error tracking live, and a tested rollback recorded in
`DESIGN.md`.

## 1. Detect the stack (don't assume)
Read `DESIGN.md`'s stack line, and confirm from the repo:
- `package.json` with `next` → Next.js · with `vite` → Vite/React · with `react-scripts` → CRA.
- `composer.json` + `artisan` → Laravel (Blade); assets usually via Vite (`npm run build`) + `php artisan`.
- Only `.html`/`.css`/`.js`, no build tool → static; "build" = minify/bundle if wanted, else serve as-is.
- **Platform build** (`style.css` theme header, a plugin main-file header, `theme.json`, Liquid, `.hbs`) → this isn't an app deploy. Hand off to `platform-wordpress` (package + install a theme/plugin zip) or `platform-adapters` (push code/CSS into the platform). The steps below are for owned-stack apps; still run `ux-verify` against the live platform URL.

## 2. Production build
Run the matching build; fix type/lint/build errors before proceeding.
```bash
# Next:        npm run build        # Vite:   npm run build  → dist/
# CRA:         npm run build        # Laravel: npm run build && php artisan optimize
# static:      (none, or your bundler)
```
Confirm the signature shipped: `signature.css` is included/imported in the built output and the
Tailwind preset's content globs cover the real template paths (Blade files included:
`*.blade.php`), so classes aren't purged.

## 3. Preview locally
Serve the production build and point `ux-verify` at the preview URL once more.
```bash
# Next: npm run start · Vite: npm run preview · static: npx serve dist
```

## 4. Deploy to the DESIGN.md target
Use the project's own CLI; let the user authenticate — never handle their tokens/secrets, never
put credentials in a file or URL. State the command, run it if they've authorized it, and report
the deployed URL.
- **Vercel:** `vercel` (preview) / `vercel --prod`. Framework auto-detected.
- **Netlify:** `netlify deploy` / `netlify deploy --prod` (set the publish dir, e.g. `dist`).
- **Static host / GitHub Pages:** push the built `dist/` per the host's flow.
- **VPS:** build locally or on the box, serve behind nginx; confirm the asset path and caching.

If a deploy step needs a login, a secret, or a billing-gated action, stop and ask the user to do
that part — then continue.

## 5. Confirm it's watchable + revertible (`app-observability`)
Before calling it shipped: error tracking is live (client + server), and the **rollback runbook in
`DESIGN.md` is filled and tested** (revert command + verify-after). For a risky change, prefer a
canary/staged rollout. A deploy you can't watch or undo isn't done.

## 6. Record it
Append to `DESIGN.md`'s decisions log: what shipped, where, and the date. That is the project's
memory for next session.

## Checklist
- [ ] ux-verify passed (no serious/critical a11y; signature eye-checks clean; perf budget met where it matters)
- [ ] Stack detected from repo, not assumed
- [ ] Production build succeeds; signature.css present; Tailwind content globs cover all templates
- [ ] Previewed the production build and re-verified
- [ ] Deployed to the DESIGN.md target via its CLI; user handled auth/secrets
- [ ] Error tracking live + rollback runbook filled and tested (app-observability)
- [ ] Deployed URL + date appended to DESIGN.md
