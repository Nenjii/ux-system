---
name: ux-realtime
description: Add live, updating data to a UI — pick polling vs SSE vs WebSocket, handle reconnect with backoff, do optimistic writes that reconcile on the server echo, and show presence/typing/live counts. Use when something must update without a refresh: a dashboard, notifications, chat, live collaboration, order/status tracking, or a map of moving things. The realtime networking layer. Pairs with app-guardrails (retries/backoff), ux-feedback (optimistic UI), and app-data (the source of truth).
---

# Realtime — polling, SSE & WebSockets

"Live" has three mechanisms with very different costs. Pick the **cheapest one that meets the
freshness need** — most "realtime" features are fine on SSE or a short poll, and a WebSocket you
didn't need is a scaling and reconnect liability. Decide per feature.

## Locked decisions (the algorithm)
| Fork | Choice |
|---|---|
| Updates every few seconds+, read-only, simple | **Polling** (or long-poll) — a timed refetch; the server stays stateless. Easiest to run. |
| Server → client stream, one-way (feeds, notifications, live metrics, progress) | **SSE** (`EventSource`) — auto-reconnect built in, plain HTTP, scales well |
| Bidirectional / low-latency / presence (chat, cursors, collaboration, games) | **WebSocket** — only when you genuinely need client→server push too |
| Reconnect | **exponential backoff + jitter**, cap the delay, resume from the last event id; show a quiet "reconnecting" state, never a dead UI |
| Write + live echo | **optimistic write** (ux-feedback) keyed with an **idempotency key**; reconcile when the server echo arrives; roll back on reject |
| Missed messages while disconnected | resume with `Last-Event-ID` (SSE) or a since-cursor (WS/poll) — **refetch the gap**, don't assume continuity |
| Fan-out / scale | a pub/sub broker (Redis, NATS, Postgres `LISTEN/NOTIFY`, or a managed service) behind the socket/SSE endpoint — don't broadcast from app memory |
| Auth | authenticate the connection on open (token in the first message / query is fine over TLS); re-check authz per subscription, server-side |
| Presence / typing | ephemeral, best-effort, TTL'd — never persisted as truth; debounce typing events |
| Backpressure | drop/coalesce stale frames (only the latest price matters); cap client buffers |

## Patterns
- **Polling done right:** refetch on an interval + on focus/visibility; `AbortController` to cancel in-flight; back off when the tab is hidden; a server cache/ETag so repeats are cheap.
- **SSE:** `new EventSource('/stream')`; the browser reconnects automatically and sends `Last-Event-ID`; the server emits `id:` per event so resume fills the gap. One-way only — writes go over normal `fetch`.
- **WebSocket:** a thin client with a reconnect wrapper (backoff + jitter, heartbeat/ping-pong to detect dead sockets); subscribe/unsubscribe messages; reconcile on reconnect by refetching subscriptions.
- **Optimistic + reconcile:** apply the change locally with a temp id + idempotency key; when the echo/broadcast returns, swap temp for real; on error, roll back and toast (ux-feedback).
- **Single connection:** multiplex channels over one socket/SSE per tab; share across tabs with a BroadcastChannel or a leader election if needed.

## Per stack
- **Next/React** → TanStack Query + `invalidate` on a socket/SSE message (let the cache be the store); or a small Zustand slice for the live channel. SSE via `EventSource`; WS via `ws`/native with a reconnect hook.
- **FastAPI** → native `WebSocket` routes or an SSE `StreamingResponse`; Redis pub/sub for fan-out; authenticate on connect; `starlette` background tasks for broadcast.
- **Laravel** → Reverb/Echo (WebSockets) or Pusher; broadcast events on model changes; private/presence channels for authz; queue the broadcast so it's off the request path.

## Checklist
- [ ] Mechanism is the cheapest that meets the freshness need (poll → SSE → WS), decided per feature
- [ ] Reconnect = backoff + jitter + resume-from-last-id; UI shows a quiet reconnecting state
- [ ] Writes optimistic + idempotency-keyed; reconcile on echo; roll back on reject
- [ ] Gaps after disconnect are refetched (Last-Event-ID / since-cursor), not assumed
- [ ] Fan-out via a pub/sub broker, not app memory; connection authenticated + authz per subscription
- [ ] Presence/typing ephemeral + debounced; stale frames coalesced (backpressure handled)
