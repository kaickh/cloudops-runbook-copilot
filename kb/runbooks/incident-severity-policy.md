# Incident Severity Policy

Use this policy to assign severity during active incidents. Severity drives paging, escalation, and executive communication.

## SEV-1 — Critical

Declare SEV-1 when any of the following apply:

- Customer-facing outage affecting a majority of users or a critical revenue path (checkout, payments, authentication).
- Confirmed or highly likely data loss, corruption, or unauthorized access to customer data.
- Complete failure of payment processing or authentication for production traffic.
- Regulatory or contractual breach risk requiring immediate executive notification.

**Response:** Page on-call immediately, assign incident commander within 15 minutes, open a war room, and update status every 30 minutes until mitigated.

## SEV-2 — Major

Declare SEV-2 when:

- A major workflow is degraded but partial service remains (elevated 5xx, severe latency on a primary API).
- A single region or AZ is impaired with customer impact.
- A deployment regression causes significant error spikes but rollback or mitigation is available.

**Response:** Page primary on-call, assign IC, provide hourly updates. Escalate to SEV-1 if impact widens or mitigation fails within 60 minutes.

## SEV-3 — Moderate

Declare SEV-3 when:

- Non-critical features are degraded with limited customer impact.
- Internal tooling outages affect engineering velocity but not customers.
- Intermittent errors below critical thresholds with a known workaround.

**Response:** Handle during business hours or via normal on-call queue. No executive comms unless requested.

## SEV-4 — Minor

Declare SEV-4 for cosmetic issues, low-traffic endpoints, or issues with no customer impact. Track in the ticket queue; no incident bridge required.

## Reclassification

Severity may be upgraded or downgraded as facts emerge. Document the reason in the incident timeline. When in doubt between two levels, choose the higher severity until ruled out.
