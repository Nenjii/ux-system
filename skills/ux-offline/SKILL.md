---
name: ux-offline
description: Make an app work offline and installable — a PWA with a service worker, a cache strategy per asset type, an app shell, offline UX, a write queue, and reconnect reconciliation. Use when the project should install to the home screen, keep working with no network, load instantly on repeat visits, or sync data captured offline (field tools, trackers, anything mobile-first). The caching/PWA layer. Pairs with ux-feedback (the on-screen offline states) and ux-realtime (live data when online).
---

# Offline & caching — PWA, service workers, sync

Not every app needs this. Add it when **install, offline use, or instant repeat-load** is a real
requirement — a field tool with no signal, a tracker used daily, anything mobile-first. If the app
is online-only and behind a login, skip it; a stale cache is worse than a spinner. Decide at
`DESIGN.md` time, don't bolt it on.

## Locked decisions (the algorithm)
| Fork | Choice |
|---|---|
| Should it be a PWA? | Yes **only if** install/offline/instant-reload matters. Otherwise no service worker. |
| App shell (HTML/CSS/JS) | **cache-first**, versioned — instant load, update in the background |
| API data | **network-first with a cache fallback** (stale-while-revalidate for lists); never serve stale money/auth/permissions |
| Static assets (img/font) | **cache-first**, immutable, hashed filenames; set long `Cache-Control` at the server too |
| User writes while offline | **queue them** (IndexedDB) and replay on reconnect with the **idempotency key** (app-guardrails) so a replay can't double-apply |
| Conflict on sync | **last-write-wins only for trivial fields**; for anything that matters, keep both + flag for the user — never silently clobber |
| SW updates | show a "new version — reload" prompt (ux-feedback toast); never hot-swap mid-session |
| Storage | IndexedDB for structured/queued data; Cache API for responses; respect quota, evict oldest |
| What's never cached | auth tokens, payment state, anything sensitive or fast-changing; bypass the SW for those |
| Offline UX | an honest offline banner + per-action "will sync when back online"; disabled destructive actions offline |

## Cache strategies, by name
- **Cache-first** → check cache, fall back to network (app shell, hashed assets). Fastest; needs versioning to update.
- **Network-first** → try network, fall back to cache (API data that must be fresh when possible).
- **Stale-while-revalidate** → serve cache now, fetch in background, update for next time (lists, feeds, avatars). The default for "fresh-ish is fine."
- **Network-only / cache-only** → explicit bypass for auth/payments (network-only) or a known static manifest (cache-only).

## Patterns
- **App shell:** precache the shell on `install`; serve it for navigations so the UI paints offline, then hydrate data.
- **Versioned caches:** name caches `twp-shell-v3`; on `activate`, delete old versions. Bump the version to ship an update.
- **Write queue:** on a failed mutation, store `{url, method, body, idempotencyKey}` in IndexedDB; a `sync` event (or a reconnect listener) replays them in order; each carries its key so the server dedupes.
- **Reconcile:** after replay, refetch the affected resource and reconcile optimistic UI (ux-feedback) with the server truth.
- **Don't cache the trap:** never cache `/api/me`, tokens, or anything `Cache-Control: no-store`; route those network-only.

## Per stack
- **Next/React** → a service worker (Workbox or hand-rolled) + a web app manifest; `next-pwa` or Workbox for routing; IndexedDB via `idb`. Register the SW after load; gate on HTTPS.
- **Vite** → `vite-plugin-pwa` (wraps Workbox) for precache + runtime routing; same manifest + IndexedDB.
- **Laravel/Blade** → serve a manifest + a static `sw.js`; precache the shell routes; API caching via the same SW. The server still sets real `Cache-Control`/ETag headers.

## Checklist
- [ ] PWA is justified (install/offline/instant-reload) — not added by reflex
- [ ] Web manifest + installable; service worker registered only over HTTPS
- [ ] App shell cache-first + versioned; old caches deleted on activate
- [ ] API network-first (SWR for lists); auth/payment/sensitive never cached
- [ ] Offline writes queued in IndexedDB, replayed with the idempotency key, reconciled on reconnect
- [ ] Conflicts handled honestly (no silent clobber); "new version — reload" prompt on SW update
- [ ] Honest offline UX: banner, per-action sync note, destructive actions disabled offline
