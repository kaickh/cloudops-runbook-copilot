# Dependency Outage Triage

Use this runbook when a downstream dependency (internal service or third-party API) is unavailable, slow, or returning errors that propagate to callers.

## Identify the failing dependency

1. Map the **caller service** (e.g. checkout) to its **direct dependencies** from the service catalog.
2. Check error logs for upstream hostnames, DNS names, or dependency client metrics.
3. Review dependency **health dashboards** and **synthetic checks**.
4. Confirm whether the issue is **regional** or **global**.

## Internal dependency outage

- Check if the dependency service itself deployed recently or is failing health checks.
- Inspect circuit breaker state — open breakers may indicate sustained failures.
- Verify service mesh / load balancer targets are healthy.
- Coordinate with the dependency owner before failing over or disabling integrations.

## Third-party outage

- Check the vendor status page and support channels.
- Enable **degraded mode** or **cached responses** if the product supports it (requires feature-flag or config approval).
- Avoid unbounded retries — they amplify load and deepen queues.
- Document vendor ticket numbers in the incident timeline.

## Mitigation options

| Option | When to use | Risk |
|--------|-------------|------|
| Failover to secondary region/vendor | Secondary is healthy and contractually allowed | Data consistency, dual-write issues |
| Queue and async processing | Sync path is non-critical | Backlog growth, delayed fulfillment |
| Graceful degradation | Partial feature acceptable | Customer experience impact |
| Disable integration | Outage is prolonged and workaround exists | Feature unavailable |

## Escalation

- Upgrade severity if the dependency blocks a revenue or auth-critical path.
- Page the **dependency service owner** for internal outages.
- Engage **vendor management** for external outages requiring contractual SLAs.

## Recovery validation

After dependency recovery, confirm caller error rates normalized, queue depth drained, and circuit breakers closed before declaring resolved.
