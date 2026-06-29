# Security Incident Policy

Follow this policy when an incident involves suspected unauthorized access, credential exposure, token abuse, or other security concerns.

## Immediate principles

- **Never expose secrets** in tickets, chat, logs attached to incidents, or runbook citations. Redact API keys, passwords, tokens, and PII before sharing.
- **Preserve evidence** — Do not delete logs, audit trails, or compromised resources until security directs otherwise.
- **Avoid destructive action** — Do not mass-revoke, wipe, or rebuild systems without security and incident commander approval; hasty action can destroy forensic data.

## When to escalate to security

- Suspicious authentication patterns (credential stuffing, impossible travel, privilege escalation).
- Leaked or committed secrets (API keys in repos, env vars in public artifacts).
- Unauthorized API access or abnormal data export volume.
- Ransomware indicators, malware, or unexplained infrastructure changes.
- Customer reports of account takeover tied to platform issues.

## First response steps

1. **Contain scope** — Identify affected accounts, services, and time window. Do not publicly disclose details.
2. **Rotate credentials** only under security guidance and with a documented blast-radius plan.
3. **Enable enhanced logging** on affected auth and API gateways if approved.
4. **Preserve logs** — Snapshot relevant audit logs to immutable storage per security playbook.
5. **Assign severity** — Most confirmed data breaches or active exploitation are **SEV-1** with legal/comms involvement.

## Communication restrictions

- Security incidents use **need-to-know** channels until cleared for broader distribution.
- Customer notification requirements are owned by security and legal — engineering provides technical facts only.
- Do not speculate about attacker identity or breach scope in status updates.

## Post-incident

- File mandatory security review within 24 hours of containment.
- Document timeline, indicators of compromise, and remediation actions.
- Update runbooks if a gap in detection or response is identified.
