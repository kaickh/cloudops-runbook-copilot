# Deployment Rollback Policy

Use this runbook when an incident begins shortly after a production deployment and rollback is a candidate mitigation.

## When to consider rollback

- Error rate or latency spiked within 30 minutes of a deploy to the affected service.
- The deploy changed application code, configuration, or feature flags tied to the failing path.
- Forward-fix would take longer than rollback and risk is acceptable.

## Pre-rollback checklist

1. **Confirm correlation** — Check deploy timestamps against metric shifts (5xx rate, latency, saturation).
2. **Identify the deploy** — Note image tag, git SHA, and who approved the release.
3. **Schema and migrations** — Determine whether the deploy included database migrations.
   - If migrations are **backward-compatible** (additive columns, nullable fields), rollback is usually safe.
   - If migrations are **destructive or non-reversible** (column drops, type changes, data transforms), **do not rollback blindly**. Coordinate with the database platform team first.
4. **Dependency impact** — Verify rollback will not break downstream consumers expecting the new API contract.

## Production rollback approval

Production rollbacks require **incident commander approval** before execution. Document:

- Current customer impact
- Rollback target (previous stable version)
- Migration status
- Estimated time to complete

## Rollback procedure

1. Pause further deploys to the service.
2. Revert to the last known-good artifact (previous container image or release tag).
3. Revert feature flags if they were part of the change.
4. Monitor error rate, latency, and saturation for 15 minutes post-rollback.
5. If metrics do not recover, rollback was not the root cause — pivot to dependency and infrastructure triage.

## Post-rollback

- File a post-incident review item if customer impact occurred.
- Block re-deploy of the faulty version until root cause is fixed and tested in staging.
