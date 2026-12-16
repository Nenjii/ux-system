---
name: ux-feedback
description: Build or audit system feedback — loading states, skeletons, optimistic UI, autosave, toasts/notifications, undo, and destructive-action safeguards. Use when adding loading or saving indicators, toasts, progress, undo, delete/confirm flows, or any "did it work?" feedback. Pairs with ux-foundations for tokens and motion, ux-realtime for live-updating data, and ux-offline for the offline write queue + PWA.
---

# Feedback, loading & safe actions

Load `ux-foundations` for tokens and motion. The guiding number is the **Doherty threshold,
400ms**: give some feedback within it or the user disconnects (under 200ms feels instant,
200–400 tolerable, over 400 breaks engagement).

## Loading — match the pattern to what you know
- **Under ~300ms: show nothing.** A flashed loader reads as a glitch.
- **Skeleton** when you know the content's shape and the wait > ~300ms — match real dimensions, animate the shimmer, keep under ~2s. A skeleton that jumps layout on load is worse than a spinner.
- **Spinner** for short (<~3s) unknown-duration waits (a button save, small fetch). Never a full-page spinner (reads as frozen).
- **Progress bar** for >~3s known-percentage waits (uploads/installs/exports), paired with time remaining / speed.
- **Optimistic UI** for reversible actions (like/save/bookmark): update instantly, reconcile in the background, roll back only on failure. (For data that streams in live, `ux-realtime` owns the reconcile-on-echo.)
- **Busy ≠ disabled:** a busy button keeps focus, shows an in-place spinner, announces progress.
- **One tap, one charge:** disable on first tap, spinner in place, idempotency key, resolve to check/error, re-enable on response.
- Don't mix spinners and skeletons in the same view.

## Autosave
- **Debounce ~800ms** of silence → one clean write; never per keystroke.
- Status is a **state machine**: typing → saving → saved → offline → error. Never show "Saved" when the write never landed.
- Offline → **queue edits locally** with a pending badge; drain oldest-first on reconnect. (When offline is a core requirement — PWA/service worker — `ux-offline` owns the durable queue + sync.)
- Concurrent edits (two tabs): **merge or warn**, never silent last-write-wins.
- Guard the exit with a `beforeunload` prompt on unsaved work.

## Toasts / notifications
- **Position:** bottom-right desktop, top edge mobile. **Never center** (covers the work).
- **Timing by severity:** info ~4s, warning ~7s, critical **until acknowledged**.
- **Max 3 visible**, queue the rest; newest in at the bottom, older float up (spring).
- Always a way out: close button (desktop), swipe (mobile), and **pause the countdown on hover**.
- Color-code by type but **never color alone** — add an icon + left accent border.

## Destructive actions — danger is a design language
- **Undo beats confirmation.** Act instantly, then offer a **time-limited undo with a visible countdown** (a draining ring/bar). "Are you sure?" punishes everyone for one person's slip.
- **Soft-delete:** set a deleted flag, keep in trash ~30 days, then purge. Deletion is a state, not an event.
- **Hold-to-confirm** for high-stakes: a ring fills ~**300ms**; release early cancels.
- **Name the verb** on the button: "Delete project", never "Yes". Place it **off the happy path** (not where confirm usually sits).
- **Red budget** — reserve red for destruction/real errors.
- **Danger zone** bordered, labeled, at the **bottom** of settings.
- **Type-to-confirm** only for the truly irreversible (e.g. type the repo name).
- **Delayed send** (e.g. 10s hold) turns a delay into a feature.

## Empty states
Four kinds — first-run, no-results, error, filtered-out — each gets its own copy + CTA. Small illustration so it reads intentional; one primary CTA that is the next real step (not "Try refreshing"); a ghost preview as onboarding.

## Checklist
- [ ] Feedback within 400ms; nothing under 300ms; skeleton/spinner/progress chosen by what's known
- [ ] Optimistic for reversible actions; busy ≠ disabled; double-submit guarded with idempotency key
- [ ] Autosave debounced ~800ms, honest state machine, offline queue, beforeunload guard
- [ ] Toasts bottom-right/top, ≤3, severity timing, hover-pause, icon + color
- [ ] Destructive: undo + visible countdown (or hold ~300ms), soft-delete window, verb label off happy path, danger zone last
- [ ] Empty states: four kinds, each its own copy + one real CTA
