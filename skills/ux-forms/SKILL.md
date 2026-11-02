---
name: ux-forms
description: Build or audit forms and input fields — validation timing, the six field states, and the specific inputs (dropdown/select, date picker, OTP, file upload, password). Use when building any form, sign-up, checkout, settings form, or input field, or when fixing validation, error states, or a specific input control. Pairs with ux-foundations for tokens.
---

# Forms & inputs

Load `ux-foundations` for tokens. Design every field state, not just the resting one. Labels
go **above** the field with helper text below — a placeholder is never a label.

## Validation timing
- **On submit = too late** (a wall of errors); **on keystroke = too early** (flags before they finish).
- **Validate on blur** — the moment focus leaves the field.
- Once a field has errored, switch to **live** so the error clears the instant it's fixed.
- Confirm correct fields with a **green check**, not just flag the broken ones.

## The six field states
default, focus, error, success, disabled, loading — each explicit:
- **Focus:** ring ≥3:1 contrast (a soft blue glow fails a11y).
- **Error:** color **+ icon + message** (border-only red fails ~12% of users); name what's wrong and how to fix it.
- **Success:** confirm **inside the field**, not a toast.
- **Disabled:** greyscale fill + `not-allowed` cursor — not opacity 0.5 (that reads as loading).
- **Loading:** in-field spinner that blocks input (stops double-submit).

## Dropdown / select
- Trigger = **48px** touch target + visible caret + hover state (not a 30px faint box).
- **Flip open upward** when space below runs out.
- Keyboard: arrows move, Enter selects, Esc closes.
- Past **~10 items**, add a search field.
- Open animation **~150ms** (50ms feels cheap, 500ms drags).

## Date picker
- **Lead with presets** (Today, Yesterday, Last 7/30 days, Last quarter ≈ 90% of cases) + a custom option.
- Custom range: hover paints a live preview, first click locks start, second locks end, edges stay draggable.
- **Two months side by side** (three on large screens) so a range can cross the boundary — never force repeated "next".
- Full keyboard: type the date, arrows move, Enter/Esc, PageUp = month, Shift+PageUp = year.
- **Mobile = full-screen sheet** (today anchored top, big confirm at the bottom), not a shrunk popover.

## OTP input
- Store the code as **one string**; the 6 boxes are a view of it.
- **Paste is the primary path:** strip non-digits (`value.replace(/\D/g,"")`) and distribute across boxes.
- Auto-advance on each digit; backspace on an empty box jumps back and clears.
- `inputmode="numeric"` + `autocomplete="one-time-code"` for OS SMS autofill.
- Throttle resend behind a visible **30s** countdown (avoids `429` bans).
- Wrong code shakes/clears/refocuses; correct code locks each box green.

## File upload
- Dropzone answers on drag-over: **border + glow + copy shift** (three signals before the drop).
- Show **percent complete + time remaining**, not a bare spinner.
- **Inline retry** that keeps the file loaded — never make them restart.
- Show **thumbnail + type + size** as proof (a filename isn't proof).
- Multi-file queue: per-item progress and per-item retry; one failure never blocks the rest.

## Password field
- Strength = **entropy** (a longer passphrase beats a mandatory symbol).
- Live **requirements checklist + strength meter** as they type; never reveal rules only after a failed submit.
- **Eye toggle** to unmask.
- **Never block paste** (password managers fill stronger credentials).
- Offer a **one-tap generated password**.

## Checklist
- [ ] Validate on blur, then live after an error; green check on success
- [ ] All six field states designed; label above, helper below; focus ring ≥3:1; error = color+icon+message
- [ ] Dropdown: 48px trigger + caret, flip near edge, keyboard, search past ~10, ~150ms
- [ ] Date picker: presets first, two months, full keyboard, mobile full-screen sheet
- [ ] OTP: one string, paste-distributes, autofill attrs, 30s resend, shake/lock feedback
- [ ] File upload: drag feedback, percent + time, inline retry, thumbnail/type/size
- [ ] Password: entropy meter + live checklist, eye toggle, paste allowed, generate option
