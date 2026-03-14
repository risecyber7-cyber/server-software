# Threat Model (Defensive Scope)

## Assets
- User accounts and API tokens
- Scan targets and findings
- Generated reports
- Infrastructure secrets (.env)

## Trust Boundaries
- Browser to API over HTTPS
- API to worker via Redis queue
- Worker to external target websites
- API/worker to PostgreSQL

## Main Risks
1. Unauthorized scanning abuse
- Mitigation: DNS TXT target verification, authenticated scan creation, per-user ownership checks.

2. SSRF / internal network probing
- Mitigation: scanner blocks private/loopback/link-local/reserved IP resolution, only HTTP/HTTPS allowed.

3. Credential theft / weak auth
- Mitigation: bcrypt hashing, JWT expiry, refresh flow, login lockout and request rate limiting.

4. Sensitive data exposure in reports
- Mitigation: report access scoped by user ownership and token auth.

5. Queue abuse / DoS
- Mitigation: rate limits on auth endpoints, worker retries with backoff, bounded scanner concurrency.

## Safe-Use Policy
- Scan only assets you own or are explicitly authorized to test.
- Do not use the platform for destructive testing.
- Platform performs non-destructive, heuristic checks only.
