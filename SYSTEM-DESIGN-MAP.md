# Full-Stack System Design Map

*How the 180 frontend concepts (9 decks) line up against the ux-system — and the backend decks that complete it.*

Two honest truths up front:

1. **Those decks are mostly *knowledge*, not *decisions*.** A design system locks the choices that repeat on every project so you stop re-deciding. But "what is the Virtual DOM" or "what is reconciliation" isn't a choice to lock — it's understanding you carry in your head. So the right question for each concept isn't "is it in a skill?" but **"is it something ux-system should *decide for me*, something it *touches*, or something I just need to *know*?"** The map below uses three marks:

   - ✅ **Encoded** — ux-system already makes this a locked decision or default. You don't re-research it.
   - 🟡 **Partial** — ux-system touches it but doesn't fully own it. A real place to deepen the system.
   - 📘 **Know-it** — this is engineering knowledge to master, not a design-system decision. ux-system won't "cover" it, and shouldn't pretend to.

2. **The decks are a frontend/app-runtime curriculum. Your ux-system is strongest exactly where they are — design, security, accessibility — and genuinely thinner where they push into runtime concerns (performance budgets, caching/PWA, state, realtime networking, observability).** Those thin spots are the most useful thing this exercise surfaces. They're listed as a punch-list at the end of Part 1.

---

## Part 1 — The 180 concepts vs. your 28 skills

### Deck 1 · Rendering (CSR/SSR/SSG and friends)
| Concept | | Where / note |
|---|---|---|
| CSR, SSR, SSG, ISR, Streaming SSR | 📘 | **The gap that matters:** ux-system has no *locked rendering-strategy decision*. See punch-list #1. |
| Hydration, Partial Hydration, Islands, RSC | 📘 | Framework knowledge; the choice follows from the strategy decision above. |
| Edge rendering | 📘 | Ties into `ux-serve` (deploy target) but not decided there. |
| Critical Rendering Path | 🟡 | `ux-web-motion` cares about first paint; not formalized. |
| Reflow & Repaint, Paint & Composite, Layout Thrashing | 📘 | Pure runtime knowledge — relevant to animation perf (`ux-web-motion` 60fps rule). |
| Virtual DOM, Reconciliation | 📘 | React internals. Know-it. |
| Lazy rendering, Pre-rendering | 🟡 | Adjacent to perf; not a locked default yet. |
| SEO & Rendering | 🟡 | `ux-serve`/`ux-landing-page` care about SEO but don't tie it to a render mode. |
| **Choosing a strategy** | 🟡→**gap** | This *should* be a ux-system decision. Punch-list #1. |

**Verdict:** Mostly know-it. The one thing worth encoding: a default decision tree for CSR vs SSR vs SSG vs ISR per project type.

### Deck 2 · Performance
| Concept | | Where / note |
|---|---|---|
| Core Web Vitals, LCP, INP, CLS, TTFB | 🟡 | Named in `ux-verify` philosophy but **no budget is enforced**. Punch-list #2. |
| Code splitting, Tree shaking, Bundle analysis | 📘→🟡 | Build-tool knowledge; a budget check could gate it. |
| Lazy loading, Image optimization | ✅ | `ux-portfolio` locks image perf (sizes, formats, loading). |
| Font loading | ✅ | `ux-foundations` signature.css fonts note (the bug you caught). |
| Prefetch & Preload, Compression | 📘 | Know-it; partly `ux-serve`. |
| Debounce & Throttle, Memoization | 📘 | Code technique. |
| Virtualized lists | 🟡 | `ux-data-table` should default to this for large sets; currently implied, not locked. |
| Web Workers | 📘 | Know-it. |
| Performance budgets | **gap** | The thing to add: numeric budgets in `ux-verify`. Punch-list #2. |

**Verdict:** 🟡 overall. `ux-verify` already *renders* at breakpoints — adding Lighthouse/CWV budgets to it is the single highest-value upgrade.

### Deck 3 · State Management
| Concept | | Where / note |
|---|---|---|
| Local/Lifted/Derived state, Prop drilling, Context | 📘 | React knowledge. |
| Global stores (Redux/Zustand/Jotai), Signals | 📘 | Library choice — a candidate locked decision (punch-list #3). |
| **Server state** (TanStack Query), Cache invalidation, Optimistic updates | ✅ | `ux-feedback` locks optimistic UI + undo; `app-data` owns the server side. |
| Autosave / persisting state | ✅ | `ux-feedback` (autosave, offline draft). |
| URL as state, Sync across tabs | 🟡 | `ux-feedback` mentions; not formalized. |
| Form state, Finite state machines | ✅🟡 | `ux-forms` locks form state; XState-style FSMs are know-it. |

**Verdict:** 🟡. The *server-state* half is encoded (your strongest runtime area). The *client-store* half is an open decision worth locking.

### Deck 4 · Networking
| Concept | | Where / note |
|---|---|---|
| REST vs GraphQL, API contracts | ✅ | `app-data` + `app-validation` + `app-spec-kit` (one schema, strict parse). |
| Pagination, Infinite scroll | ✅ | `ux-data-table` + constitution (keyset pagination). |
| Retries & backoff, Timeouts, Circuit breakers | ✅ | `app-guardrails` + constitution Article VIII. |
| Rate limits (client handling), Error handling | ✅ | `app-guardrails`. |
| CORS | ✅ | `app-security`. |
| Offline queue | ✅ | `ux-feedback`. |
| **Polling, WebSockets, SSE (realtime)** | **gap** | Not covered. Punch-list #4. |
| Request dedup / cancellation, Batching | 🟡 | Server-state libs give some; not locked. |
| HTTP caching / ETags | 🟡 | Overlaps caching deck; see punch-list #5. |
| HTTP/2 & HTTP/3, BFF pattern | 📘 | Know-it; BFF touched by `app-data`. |

**Verdict:** ✅ strong on resilience (retries/timeouts/idempotency), **gap on realtime.**

### Deck 5 · Caching
| Concept | | Where / note |
|---|---|---|
| Browser cache, CDN, Cache busting, Versioned assets | 🟡 | `ux-serve` territory; not formalized. |
| Service Workers, Cache API, PWA, Offline-first, App shell, Precaching, Background sync | **gap** | Not a skill. Punch-list #5. (You've *shipped* PWAs — Silver Fox — so this is codifying what you already do.) |
| SWR / stale-while-revalidate | ✅ | `app-data`/`ux-feedback` pattern. |
| localStorage / sessionStorage / IndexedDB, Storage quotas | 📘 | Know-it. |
| Push notifications, Data sync, Conflict resolution | 📘🟡 | Know-it; conflict resolution is hard and worth a note in the PWA skill. |

**Verdict:** **Biggest clean gap.** A `ux-offline` / PWA skill would encode caching strategy, service-worker lifecycle, and offline UX in one place.

### Deck 6 · Architecture
| Concept | | Where / note |
|---|---|---|
| Component design, Design systems, Theming | ✅✅ | This *is* ux-system — `ux-components`, `ux-foundations`, `ux-style-directions`. Your home turf. |
| Atomic design, Separation of concerns, Clean architecture, Documentation | ✅🟡 | Philosophy baked into the lifecycle. |
| Plugin architecture, Shared libraries | ✅ | ux-system itself is a plugin; meta-covered. |
| Config-driven UI, Feature flags | 🟡 | `app-cms` touches config; flags are a gap. |
| Monorepos, Micro-frontends, Module Federation, Folder structure, Feature modules, Routing, Dependency boundaries, Code ownership, Scalability | 📘 | App-architecture knowledge — not design-system decisions. A `project-architecture` note could set defaults (folder structure, routing) but most is know-it. |

**Verdict:** ✅ on design/component/theme architecture (strongest deck for you); 📘 on app/repo architecture.

### Deck 7 · Security
| Concept | | Where / note |
|---|---|---|
| XSS, CSRF, CSP, CORS, Clickjacking, Iframe sandboxing, Permissions-Policy | ✅ | `app-security` + constitution Article II. |
| Secure cookies, Token storage, Session timeout | ✅ | `app-security`. |
| OAuth PKCE, JWT, Auth flows | ✅ | `app-security`. |
| Input sanitization | ✅ | `app-validation` + `app-security`. |
| Dependency audits, SRI, Third-party scripts | ✅ | `app-security` + constitution (pinned, audited in CI). |
| HTTPS, Security headers | ✅ | Article III + II. |
| No secrets in frontend | ✅ | Article VII. |

**Verdict:** ✅✅✅ **Best-covered deck.** `app-security` + the constitution hit ~20/20. This is your signature's real moat (fitting — it's your cybersecurity background encoded).

### Deck 8 · Accessibility
| Concept | | Where / note |
|---|---|---|
| Semantic HTML, ARIA, Keyboard nav, Focus mgmt, Skip links | ✅ | `ux-foundations` a11y floor + `ux-usability`. |
| Screen readers, Live regions, Accessible modals | ✅ | `ux-overlays` (focus trap, live regions). |
| Color contrast, Alt text | ✅ | `ux-foundations` (4.5:1 / 3:1) + verified by `ux-verify`. |
| Forms & labels | ✅ | `ux-forms`. |
| Reduced motion | ✅ | `ux-web-motion` (prefers-reduced-motion). |
| **Testing with axe** | ✅ | `ux-verify` ships axe-core — you *automated* this. |
| WCAG levels | ✅ | `ux-foundations`. |
| i18n, RTL, Date/number formats, Pluralization, Locale routing, Translation workflow | ✅🟡 | `ux-usability` covers i18n/RTL/locale; translation *workflow* is lighter. |

**Verdict:** ✅✅ **Second-best deck.** You don't just know a11y — `ux-verify` *enforces* it on every build. That's rare.

### Deck 9 · Observability
| Concept | | Where / note |
|---|---|---|
| Error tracking (Sentry), Frontend logging, Source maps | 🟡 | `app-guardrails` says "structured logs"; no tool wiring. Punch-list #6. |
| RUM, Performance monitoring, Session replay | **gap** | Not covered. |
| Product analytics, A/B testing | **gap** | Not covered (arguably out of scope — it's growth, not system health). |
| **Unit / Component / E2E tests, Playwright** | ✅🟡 | `ux-verify` runs Playwright for render+a11y; a full *test strategy* (unit/component/contract) is lighter. |
| Visual regression | 🟡 | `ux-verify` screenshots exist; no baseline diffing yet. |
| Contract tests | 🟡 | `app-spec-kit` acceptance criteria; not automated. |
| CI checks | ✅ | `code-review` GitHub Action. |
| Canary releases, Rollbacks | 🟡 | `ux-serve` deploys; rollback not formalized. |
| Alerting, Dashboards | 🟡 | `app-guardrails` mentions; no wiring. |

**Verdict:** 🟡. You have the *verification* half (Playwright+axe+CI). The *production-monitoring* half (Sentry, RUM, alerts, rollback) is the gap. Punch-list #6.

---

### The punch-list — genuine ux-system gaps these decks exposed
These are the six places worth turning into locked decisions, in rough priority:

1. **Rendering-strategy decision** → add a decision tree to `ux-foundations` (static site→SSG, content+SEO→SSR/ISR, app-behind-login→CSR/RSC). *Small, high-leverage.*
2. **Performance budgets in `ux-verify`** → add Lighthouse/CWV thresholds (LCP < 2.5s, INP < 200ms, CLS < 0.1) that fail the gate, like axe does. *Reuses existing tool.*
3. **Client-state decision** → lock a default store (e.g. Zustand for app state, TanStack Query for server state) so you stop re-choosing. *One line in the algorithm.*
4. **Realtime networking** → a `ux-realtime` note: when to poll vs SSE vs WebSocket, reconnect/backoff, optimistic + reconcile. *Fills the Networking gap.*
5. **Offline / PWA / caching** → a `ux-offline` skill: service-worker lifecycle, cache strategies (cache-first vs network-first), app shell, offline UX. *Codifies what you already ship.*
6. **Production observability** → extend `app-guardrails` or add `app-observability`: error tracking (Sentry) wiring, structured logs → dashboards, SLOs/alerts, rollback procedure. *Completes the loop with `ux-verify`.*

Net read: **of the 180, you've effectively *encoded or automated* the design, security, and accessibility thirds (~60 concepts) — the parts most devs only *know*.** The runtime-performance and production-operations concepts are where the honest learning-and-building room is, and they map cleanly onto six additions.

---

## Part 2 — The backend decks that complete it

Those 9 decks stop at the browser and the app runtime. "Truly functional systems" need the server, data, and operations half. Here's the complementary curriculum in the same 20-per-deck shape — and where each already peeks into your ux-system's *engineering tier*, so you can see it's not starting from zero.

### Deck 10 · Databases & Data
Relational vs NoSQL · Data modeling · Normalization vs denormalization · Indexing · Query optimization (EXPLAIN) · Transactions & ACID · Isolation levels · Connection pooling · Replication · Sharding / partitioning · CAP theorem · Eventual consistency · Caching layer (Redis) · Migrations · Soft deletes · Geospatial (PostGIS) · Full-text search · Backups & recovery · Read/write splitting · **Choosing a database**
→ *Already in ux-system:* `app-data` (schema, migrations, indexing, transactions, soft-delete, PostGIS), constitution Article VIII (pooling, indexes, keyset pagination). **This deck is the most-covered backend one — you built it alongside the frontend.**

### Deck 11 · Distributed Systems & Scalability
Horizontal vs vertical scaling · Load balancing · Statelessness · **Idempotency** · Rate limiting · Circuit breakers · Retries & backoff · Message queues · Event-driven architecture · Pub/Sub · Eventual consistency · Consensus (Raft/Paxos) · Leader election · Distributed locks · Idempotency keys · Saga pattern · CQRS · Backpressure · Graceful degradation · Capacity estimation
→ *Already in ux-system:* constitution Articles IV (idempotency keys), VIII (rate limit, queues, circuit-break, fail-safe), IX (graceful degradation). `app-guardrails` carries retries/backoff. **Your constitution is already a distributed-systems guardrail set** — this deck is its textbook.

### Deck 12 · APIs & Services
REST · GraphQL · gRPC · API versioning · Pagination · Auth (OAuth/JWT) · API gateway · BFF · Webhooks · Rate limiting · Idempotency · Contract testing · OpenAPI / schema · Error semantics · Status codes · Bulk endpoints · Long-running jobs (async + polling) · Service discovery · Pagination cursors · **API design principles**
→ *Already in ux-system:* `app-validation` (one schema, strict parse), `app-data` (safe queries, BFF), `app-spec-kit` (contracts/acceptance), constitution II/IV/VIII (authz, idempotency, rate limit). Webhooks keyed-once is Article IV.

### Deck 13 · Infrastructure & Operations
Containers (Docker) · Orchestration (K8s) · CI/CD · Infrastructure-as-Code (Terraform) · Environments (dev/stage/prod) · Secrets management · Blue-green / canary deploys · Rollbacks · Monitoring (metrics/logs/traces) · Alerting · SLIs / SLOs / SLAs · Autoscaling · CDN · DNS · Reverse proxy · Zero-downtime deploys · Disaster recovery · Cost optimization · Observability (OpenTelemetry) · On-call / incident response
→ *Already in ux-system:* `ux-serve` (build/preview/deploy, stack detection), `code-review` (CI), constitution VI/VII (audit logs, secrets management). **This is the backend deck with the most room** — it's the mirror of the frontend's Observability gap (punch-list #6), and the two should share one monitoring/rollback story.

### Deck 14 · System Design Method *(the thinking, not a tech list)*
Requirements gathering (functional + non-functional) · Capacity / back-of-envelope estimation · API design first · Data model · High-level architecture diagram · Identify the bottleneck · Scaling the bottleneck · Caching strategy · Database choice & trade-offs · Consistency vs availability trade-off · Failure modes & single points of failure · Monitoring & alerting plan · Security & authz pass · Cost & complexity trade-off · **Articulating trade-offs out loud** · Iterating on the design
→ *Already in ux-system:* `app-spec-kit` **is this method, operationalized** — constitution → specify → clarify → plan → tasks → analyze → implement. The `twp-architect` agent runs it. This deck is the reasoning `app-spec-kit` assumes you can do.

---

## How this rounds out to full-stack

Picture it as two halves meeting at the API contract:

```
  FRONTEND / RUNTIME                    BACKEND / PLATFORM
  (decks 1–9)                           (decks 10–14)
  ─────────────────                     ─────────────────
  Rendering ─┐                          ┌─ Databases & Data
  Performance│                          │  Distributed Systems
  State      │   ux-verify   contract   │  APIs & Services
  Networking ├──  app-check  ◄══════►   ├─ Infrastructure & Ops
  Caching    │   code-review   schema   │  System Design Method
  Architecture                          │
  Security ──┤  ◄── shared: app-security, app-validation,
  A11y       │       app-guardrails, app-data, app-spec-kit,
  Observability      the constitution ──┘
```

The **engineering tier you already built** (`app-security`, `app-validation`, `app-data`, `app-guardrails`, `app-spec-kit` + the constitution) is *exactly* the bridge — it's backend-shaped already. So full-stack system design, for you, isn't two disconnected curricula. It's:

- **Frontend decks** → you've encoded the design/security/a11y third; master the runtime third (punch-list 1–6).
- **Backend decks** → your constitution already encodes idempotency, validation, audit, secrets, throughput, DB discipline; the open ground is **infrastructure & operations** (deck 13) and the **estimation/trade-off reasoning** of deck 14.
- **They meet** at the contract — which `app-spec-kit` and `app-validation` already make the single source of truth.

**One-line takeaway:** you don't have a frontend system and a missing backend one. You have a signature that's **deep on design + security + data-discipline** and **shallow on runtime-performance + production-operations** — and both gaps live on the *same* axis (observability/perf/rollback), frontend and backend. Close that one axis and the system is genuinely full-stack.

---

*Want these turned into real skills? The six punch-list items and deck-13 ops gap are all addable to ux-system as locked decisions — say the word and I'll draft `ux-offline`, performance budgets in `ux-verify`, the rendering-strategy tree, and an `app-observability` skill.*
