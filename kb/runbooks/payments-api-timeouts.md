# Payments API Timeouts

Use this runbook when the payments API exhibits elevated latency, timeouts, or connection errors.

## Symptoms

- Clients report `504 Gateway Timeout` or `context deadline exceeded` calling `/payments` or `/charges`.
- Elevated `payments_request_duration_p99` without a matching traffic spike.
- Connection pool timeout errors in payments service logs referencing the database or external PSP.
- Checkout failures with payment-step errors while cart and catalog remain healthy.

## Triage steps

1. **Traffic and error mix** — Separate timeouts from 4xx validation failures and hard 5xx.
2. **Deploy correlation** — Note any payments API deploy in the last 60 minutes; check pool size and timeout config changes.
3. **Database health** — Payments is DB-heavy. Check connection pool metrics, query latency, and lock waits on ledger tables.
4. **External PSP** — Verify payment processor status, API latency, and certificate expiry.
5. **Network path** — Look for security group, NAT, or service-mesh changes affecting egress to the PSP.

## Connection pool timeouts after deploy

A common pattern: deploy increases pod count or raises per-pod concurrency without increasing database `max_connections`. Symptoms appear minutes after deploy as pools exhaust.

Mitigations:

- Temporarily reduce payments API replicas to lower total connection demand.
- Confirm pool `max_size` × replica count stays below database connection budget.
- Escalate to DB platform if limits are hit.

## Timeouts vs overload

- **Timeouts with low CPU** — Often dependency or pool wait; inspect downstream latency.
- **Timeouts with high CPU** — Possible hot loop, GC pressure, or thread starvation; check profiling and thread dumps.

## Escalation

- **SEV-1** if no payments can complete in production.
- Involve **payments service owner**, **DB platform**, and **PSP liaison** as needed.
- Do not retry storm external PSP calls — use circuit breakers and backoff per platform standards.
