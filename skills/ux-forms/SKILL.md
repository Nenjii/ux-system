---
name: ux-forms
description: Build or audit forms and input fields — validation timing, accessible error handling, the six field states, and the specific inputs (dropdown/select, date picker, OTP, file upload, password). Use when building any form, sign-up, checkout, settings form, or input field, or when fixing validation, error states, or a specific input control. Pairs with ux-foundations for tokens and app-validation for server-side checks.
---

# Forms & inputs

Load `ux-foundations` for tokens. Design every field state, not just the resting one. Labels
go **above** the field with helper text below — a placeholder is never a label. Give each field
the right `type` and `autocomplete` token (`email`, `tel`, `name`, `street-address`…) so the
browser can fill it (WCAG 1.3.5), and never ask for the same thing twice in one flow (WCAG 3.3.7).
Every animation here respects `prefers-reduced-motion: reduce` — swap movement for a color change.

## Validation timing
- **On keystroke = too early** (flags before they finish). **Validate on blur** — when focus leaves a field they typed in, not one they only tabbed past.
- Fixed-length fields (card, ZIP, OTP) can check the moment they reach full length.
- Once a field has errored, switch to **live** so the error clears the instant it's fixed.
- Confirm correct fields with a **green check** (an icon, so it doesn't rely on color).
- **Submit is the backstop:** re-check every field on submit, and the server re-checks everything (`app-validation`). Client checks are UX, not trust.
- Keep submit **enabled**; a failed submit shows the errors. A disabled button can't say what's missing.
- Short or high-stakes forms can skip inline checks and validate on submit only (the GOV.UK default) — test which suits your users.

## Errors, wired for assistive tech
- `<label for>` ↔ `id` on every field; radios and checkboxes sit in a `<fieldset>` with a `<legend>`.
- Link helper and error text with `aria-describedby`; add the error's id only while it shows (described text is read even when hidden).
- `aria-invalid="true"` only while the field is in error.
- Mark required (or, when most are required, optional) in the label's text — not color or a lone asterisk.
- **Failed submit:** an error summary at the top (heading + a link to each broken field) takes focus; on a short form, focus the first invalid field instead. On a full page reload, prefix `<title>` with "Error:".
- Error text says what's wrong and how to fix it ("Enter a date in the past"), never just "Invalid".

## The six field states
default, focus, error, success, disabled, loading — each explicit:
- **Focus:** ring ≥3:1 against its surroundings (WCAG 1.4.11; 2.4.13 adds a ≥2px perimeter), never hidden under a sticky header (2.4.11). A soft blue glow fails.
- **Error:** color **+ icon + message** — a border-only red is lost on color-blind users (about 1 in 12 men, 1 in 200 women).
- **Success:** confirm **inside the field**, not a toast.
- **Disabled:** avoid it where you can — show why something is unavailable instead. When you must: a distinct greyscale fill + `not-allowed` cursor, with the label still readable (WCAG exempts disabled controls from contrast, so nothing else will force it).
- **Loading:** an async check (username taken?) shows an in-field spinner but never blocks typing. On submit, the button shows busy and ignores repeat clicks; the server dedupes too.

## Dropdown / select
- Start from native `<select>`; style it with `appearance: base-select` where supported (Chromium; others fall back to the OS menu). Go custom only for search or rich options, built to the APG combobox/listbox pattern.
- Trigger = **48px** tall (WCAG's floor is 24px; 48 is the signature) + visible caret + hover state.
- **Flip open upward** when space below runs out.
- Keyboard: arrows move, Enter selects, Esc closes, Home/End jump, typing a letter jumps to a match.
- Past **~10 items**, add a search field.
- Open animation **~150ms** (50ms feels cheap, 500ms drags).

## Date picker
- **Known dates** (birthday, passport expiry) are **typed** — day/month/year fields, `autocomplete="bday"` for birth dates — not a calendar.
- Calendars are for choosing near dates and ranges (bookings, reports). Always allow typing the date too, with the format in the hint.
- **Range filters and reports lead with presets** (Today, Last 7/30 days, Last quarter) + a custom option.
- Custom range: hover paints a live preview, first click locks start, second locks end, edges stay draggable.
- **Two months side by side** (three on large screens) so a range can cross the boundary — never force repeated "next".
- Keyboard (APG): arrows = day/week, Home/End = week start/end, PageUp/Down = month, Shift+PageUp/Down = year, Enter/Space selects, Esc closes and returns focus.
- **Mobile = full-screen sheet** (today anchored top, big confirm at the bottom), not a shrunk popover.

## OTP input
- Prefer **one `<input>`** (`type="text"`, `autocomplete="one-time-code"`) and draw the boxes as styling. If you render separate boxes, the code is still **one string** they view, and paste/autofill fills every box.
- Numeric codes: `inputmode="numeric"`; on paste strip non-digits. Codes with letters: keep letters (strip only spaces and dashes), default keyboard, uppercase if case doesn't matter. Never `type="number"` (it drops leading zeros).
- Auto-advance on each character; backspace on an empty box jumps back and clears.
- SMS codes: end the message with `@yourdomain.com #123456` so supporting browsers fill it in one tap (WebOTP).
- Resend behind a visible countdown (~30s); the server rate-limits wrong attempts.
- Wrong code: shake (no movement under reduced motion), clear, refocus, and say it in text a screen reader announces. Correct code locks each box green.

## File upload
- A real `<input type="file">` behind a visible **Choose file** button; the dropzone is an extra, never the only way in (keyboard, phones, WCAG 2.5.7).
- State type and size limits up front; check them in the browser (`accept` + size) **before** the upload starts. The server checks the content again (`app-security`).
- Dropzone answers on drag-over: **border + glow + copy shift** (three signals before the drop).
- Show **percent complete + time remaining**, not a bare spinner; announce when it's done.
- **Inline retry** that keeps the file loaded — never make them restart.
- Show **thumbnail + type + size** as proof (a filename isn't proof).
- Multi-file queue: per-item progress and per-item retry; one failure never blocks the rest.

## Password field
- **Length, not composition:** a minimum length (NIST SP 800-63B-4: 15 if the password is the only factor, 8 with MFA), allow at least 64 characters and spaces, and **no** "must contain a symbol" rules.
- Check new passwords against a **breached/common-password list**, and say why one was rejected.
- Show the length rule before they type. A strength meter is optional guidance, not a gate.
- **Eye toggle** to unmask.
- **Never block paste**; `autocomplete="new-password"` on sign-up and change, `current-password` on sign-in, so password managers save and fill (WCAG 3.3.8).
- Let the browser suggest a strong password (`new-password` triggers it); add your own generator only if you need one.
- No password hints, no security questions, no forced periodic changes.

## Checklist
- [ ] `type` + `autocomplete` on every field; label above, helper below; nothing asked twice
- [ ] Blur (not keystroke), live after an error, green check; submit re-checks all; server validates; submit stays enabled
- [ ] Labels tied by `for`/`id`; errors via `aria-describedby` + `aria-invalid`; required marked in text; error summary or first-field focus on failed submit
- [ ] All six states; focus ring ≥3:1 and unobscured; error = color+icon+message; loading never blocks typing
- [ ] Dropdown: native first, 48px trigger + caret, flip near edge, full keyboard, search past ~10, ~150ms
- [ ] Date picker: known dates typed; calendar also typeable; presets only for range filters; APG keyboard; mobile sheet
- [ ] OTP: single input (or one string), strip non-digits only for numeric codes, autofill attrs, server rate limit, text feedback
- [ ] File upload: Choose-file button + dropzone, type/size checked before upload, percent + time, inline retry, thumbnail/type/size
- [ ] Password: minimum length + breached-list check, no composition rules, eye toggle, paste allowed, `new-password`/`current-password`
- [ ] Every animation respects `prefers-reduced-motion`
