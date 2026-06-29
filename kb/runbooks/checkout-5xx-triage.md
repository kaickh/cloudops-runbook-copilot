# Checkout API 5xx Triage

Use this runbook when the checkout API returns elevated 5xx errors affecting customer purchases.

## First 10 minutes

1. **Confirm scope** — Is this all checkout traffic or a subset (region, payment method, merchant)?
2. **4xx vs 5xx** — 4xx often indicates client or validation issues; 5xx indicates server, dependency, or infrastructure failure. Focus triage on 5xx.
3. **Recent deploys** — Check whether checkout, cart, or payment-adjacent services deployed in the last hour. If yes, follow the deployment rollback policy.
4. **Dashboards** — Open checkout error rate, latency, and saturation dashboards for prod.

## Common causes

| Signal | Likely cause | Next step |
|--------|--------------|-----------|
| 5xx spike after deploy | Regression in checkout service | Consider rollback; compare canary vs stable |
| Timeouts to payments API | Downstream payments dependency | See payments-api-timeouts runbook |
| DB connection errors | Pool exhaustion or DB incident | See database-connection-pool runbook |
| 502/503 from gateway | Ingress or upstream overload | Check gateway health and upstream pod restarts |
| Feature-flagged code path | Bad flag rollout | Disable flag in staging first, then prod with approval |

## Dependency checks

- **Payment provider** — Status page, error codes, timeout rate to external PSP.
- **Database** — Replication lag, connection count, slow queries on order tables.
- **Inventory / pricing** — Secondary services can block checkout completion.

## Escalation path

- **SEV-2 or SEV-1** if checkout is fully unavailable or revenue impact is confirmed.
- Page **checkout service owner** and **payments on-call** if errors correlate with payment calls.
- Engage **incident commander** for prod rollback or feature-flag changes affecting revenue.

## Communication

- Post customer-facing status only after IC approves messaging.
- Include: impacted regions, workaround (if any), and ETA for next update.
