# Postfiatd RPC agent-safety assessment

Pinned upstream: `postfiatorg/postfiatd`
`0085a1ff885d6a446369cf73a4430f75af22be55`. Permalinks to that commit;
lines verified with `grep -n` on a local checkout. Labels:
[source] = pinned source, [modelled] = policy model in this pack,
[live] = live-tested (none — no node was run).

## Inventory [source]

| Element | Evidence |
|---|---|
| Roles GUEST, USER, IDENTIFIED, ADMIN, PROXY, FORBID; ADMIN unlimited + all commands | https://github.com/postfiatorg/postfiatd/blob/0085a1ff885d6a446369cf73a4430f75af22be55/src/xrpld/rpc/Role.h#L44 |
| Method table with per-method required role (59 single-line entries script-extracted: 16 ADMIN, 43 USER; full table has more multi-line entries, 23 ADMIN / 50 USER role tokens counted by grep) | https://github.com/postfiatorg/postfiatd/blob/0085a1ff885d6a446369cf73a4430f75af22be55/src/xrpld/rpc/detail/Handler.cpp#L86-L143 |
| Example ADMIN methods: blacklist, can_delete, connect, consensus_info, fetch_info, get_counts, ledger_request, log_level | Handler.cpp#L98-L137 (same permalink range) |
| Admin auth via admin_user/admin_password params compared to port config | https://github.com/postfiatorg/postfiatd/blob/0085a1ff885d6a446369cf73a4430f75af22be55/src/xrpld/rpc/detail/Role.cpp#L36-L42 |
| FORBID role path | https://github.com/postfiatorg/postfiatd/blob/0085a1ff885d6a446369cf73a4430f75af22be55/src/xrpld/rpc/detail/Role.cpp#L106 |
| Unlimited-resources check by role | https://github.com/postfiatorg/postfiatd/blob/0085a1ff885d6a446369cf73a4430f75af22be55/src/xrpld/rpc/detail/Role.cpp#L125-L149 |
| Resource charging per request incl. malformed-RPC fee | https://github.com/postfiatorg/postfiatd/blob/0085a1ff885d6a446369cf73a4430f75af22be55/src/xrpld/rpc/detail/ServerHandler.cpp#L467-L519 |

Extracted inventory: `checker/inventory.json` (method, role, source
line for each of the 59 single-line entries).

## Agent policy model [modelled]

External agents get: USER methods only, authenticated identity
required, per-agent resource budget, ADMIN methods always denied
even with credentials (agents must never hold admin_user/password).
Checker cases (`evidence/checker.log`): allowed-public
(account_info ALLOW), denied-admin (can_delete REJECT),
unauthenticated (REJECT), rate-limit-exceeded (REJECT).

## Findings (severity)

1. **HIGH** [source] Admin authentication is a shared
   user/password pair in request params (Role.cpp#L36-L42) — no
   per-operator identity, no token expiry; an agent holding it has
   full ADMIN (can_delete, connect, log_level...). Agents must be
   structurally barred from admin credentials.
2. **MEDIUM** [source] USER surface is broad (50 role tokens) and
   includes state-adjacent methods; an agent allowlist should be
   narrower than "all USER".
3. **MEDIUM** [source] Rate limiting is resource-charge based
   (ServerHandler.cpp#L467) with unlimited roles exempt
   (Role.cpp#L125); agent budgets need explicit caps, modelled here.
4. **LOW** [source] Method table mixes single/multi-line entries,
   making script extraction partial (59 of the table) — inventory
   tooling must parse the full table, not grep.

## Remediation

Agent gateway in front of RPC: allowlist USER methods per agent,
strip admin params, per-agent resource budget + audit log, never
expose admin port to agent networks, rotate admin password if ever
shared with automation.

Claim-to-evidence: inventory rows → permalinks; checker claims →
`evidence/checker.log`; digests → `evidence/SHA256SUMS` covering
report/scripts/logs. Not live-tested against a running node.
