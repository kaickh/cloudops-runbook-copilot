# Database Connection Pool Exhaustion

Use this runbook when services report database timeouts, "too many connections", or pool-wait metrics climbing after traffic spikes or deploys.

## Symptoms

- Application logs show `connection pool timeout`, `HikariPool exhausted`, or ORM wait-timeout errors.
- P95/P99 latency spikes on DB-backed endpoints while CPU on app pods looks normal.
- Database metrics show `active_connections` near `max_connections` or elevated `connection wait time`.
- Sudden increase in 5xx on checkout, payments, or other DB-heavy APIs after a deploy that changed pool settings or worker count.

## Immediate diagnostics

1. Check **active connections** and **max connections** on the primary database instance.
2. Compare **app replica count** and **pool size per pod** — total potential connections = replicas × pool_max.
3. Review recent deploys for pool configuration changes (`max_pool_size`, `connection_timeout`, idle settings).
4. Look for slow queries or lock contention increasing connection hold time.
5. Check for connection leaks in new code paths (unclosed sessions, missing context managers).

## Safe mitigations

- **Reduce app concurrency** temporarily (scale down replicas or lower per-pod worker threads) if total connection demand exceeds DB capacity. This trades throughput for stability.
- **Kill long-running idle or blocked sessions** only with DBA approval and during an active incident.
- **Enable or tighten query timeouts** to release connections faster.
- **Route read traffic** to replicas if the workload is read-heavy and replicas have headroom.

## What not to do

- Do **not** scale up application workers without verifying the database can accept additional connections. Scaling apps without DB headroom worsens pool exhaustion.
- Do **not** raise `max_connections` on the primary without capacity planning — it can mask the problem and cause OOM on the DB host.

## Escalation

Escalate to the **database platform team** when:

- Connection counts are at hard limits and customer impact is ongoing.
- Suspected connection leaks require query-level investigation.
- Failover, read-replica promotion, or parameter changes are needed.

Include: service name, pool settings, connection graphs, recent deploy SHA, and sample error logs (redacted).
