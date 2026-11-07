---
name: ux-portfolio
description: Build or audit a portfolio site — for a designer, developer, photographer, writer, or agency — where the work is the hero: selected-work grid, case-study pages (brief → role → process → outcome), about, services, social proof, and a clear hire-me CTA, with image performance and share/SEO metadata. Use when a client (or the owner) needs a portfolio, personal site, or "showcase my work" site. Ships a case-study/content-intake template. Pairs with ux-blueprint, ux-style-directions (minimalist/editorial), ux-components, ux-web-motion.
---

# Portfolio sites

A portfolio's job is to get the person hired or believed. The rule that drives every decision:
**the work is the hero — show, don't tell, and curate hard.** The signature chrome stays quiet
(usually the **minimalist** or **editorial** style direction) so the work carries the color.
Load `ux-foundations` for tokens; plan the pages with `ux-blueprint` first.

## Locked decisions (the algorithm)
| Fork | Choice |
|---|---|
| Hero | name + **what you do + for whom** in one line (not "Welcome to my portfolio"); optional portrait; one CTA |
| What to show | **3–6 best projects, curated** — not everything. A tight, strong set beats a big mediocre one |
| How work is shown | big, real thumbnails; the work is the brightest thing on the page; chrome is grey |
| Each project | a **case study**, not just a final shot: brief → your role → process → outcome (+ a result/metric where real) |
| Style direction | **minimalist** (default) or **editorial**; let the work be the color; one accent for links/CTA only |
| About | short bio, what you do, approach, credibility (clients/experience) — human, not a résumé dump |
| Services (freelancers) | what you offer + how to work with you, if the goal is to get hired |
| Social proof | one real testimonial (name, role, result) and/or client logos |
| Contact / CTA | **one clear way to hire** (email or a short form) + availability status; repeated in the footer |
| Performance | optimized responsive images (WebP/AVIF, `srcset`, lazy-load below the fold) — portfolios are image-heavy and bounce if slow |
| Share / SEO | OG + Twitter meta (portfolios get shared), a real `<title>`, favicon, sitemap |
| Motion | restrained (`ux-web-motion`): scroll reveals on work, hover lift on cards; never autoplay audio |
| Stack | static (fast, cheap) or Next; if the **client updates it themselves**, add a light CMS (`app-cms`: MDX/Payload/Statamic) |

## The page set (plan with ux-blueprint)
- **Home:** hero → selected work (3–6) → a line about you → contact CTA. Often that's the whole site.
- **Work / project index** (if many): a filterable grid; still curated.
- **Case-study page** (one per project): the differentiator — see below.
- **About:** bio, approach, credibility, maybe a portrait and a CV link.
- **Services / contact:** what you offer, how to start, the hire-me path.

## The case study (where portfolios win or lose)
Weak portfolios show only the final picture. Strong ones show the **thinking**:
1. **Context:** client/brief, your role, the constraints, the timeline.
2. **Problem:** what needed solving (the real goal, not "make it pretty").
3. **Process:** sketches, iterations, decisions — show the work behind the work.
4. **Outcome:** the final result + a measurable impact where it exists (traffic, conversion, launched, awarded). No invented metrics — if there's no number, show the shipped thing.
5. **Reflection** (optional): what you learned / would do next.
Lead each case study with its strongest visual; one idea per scroll section.

## By portfolio type
- **Designer / creative:** image-forward, big visuals, minimalist frame; case studies with process.
- **Developer:** project cards with the stack + a live link + repo; a technical-direction feel (mono, dense) suits — like a terminal-style personal site; show shipped apps, not just code.
- **Photographer / visual:** the grid *is* the site; near-zero chrome, full-bleed images, fast lightbox; metadata minimal.
- **Writer:** text-forward, editorial direction, excerpts with links; readability (≥16px, ~66ch) over imagery.
- **Agency:** work grid + services + proof + a strong contact funnel; more marketing (ties to `ux-landing-page`).

## Avoid (common portfolio mistakes)
Showing everything instead of the best; case studies that are just a hero shot with no process or
result; slow-loading full-res images; no obvious way to contact/hire; a generic hero; autoplay
music or heavy intros that delay the work; dark-on-dark unreadable text; broken/dead project links.

## Checklist
- [ ] Work is the hero; chrome is grey; 3–6 curated projects, not everything
- [ ] Hero says what you do + for whom in one line; one CTA
- [ ] Each project is a case study (brief → role → process → outcome); real results only
- [ ] Minimalist/editorial direction; one accent for links/CTA
- [ ] About is human; social proof is one real testimonial/logos
- [ ] One clear hire-me path + availability, repeated in footer
- [ ] Images optimized (WebP/AVIF, srcset, lazy-load); fast first load
- [ ] OG/Twitter meta + title + favicon + sitemap; every project link works
- [ ] Restrained motion, no autoplay audio; passes `ux-verify` (a11y + breakpoints)
- [ ] If the client self-updates: a light CMS wired (`app-cms`)
