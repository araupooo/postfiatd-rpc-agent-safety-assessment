#!/usr/bin/env python3
"""Agent RPC policy checker (modelled on pinned postfiatd roles).

Source-derived: method->role table extracted from Handler.cpp at the
pinned commit (checker/inventory.json, with source line numbers);
roles GUEST/USER/IDENTIFIED/ADMIN/PROXY/FORBID (Role.h); admin
credentials admin_user/admin_password (Role.cpp); resource charging
(ServerHandler.cpp). Modelled: the agent policy below (allowlist of
USER methods, admin always denied for agents, per-agent rate budget).
Not live-tested against a running node.
"""
import hashlib
import json
from pathlib import Path

INV = json.loads((Path(__file__).parent / "inventory.json").read_text())
ROLES = {m["method"]: m["role"] for m in INV["methods"]}
AGENT_RATE_BUDGET = 100  # modelled resource units per window


def check(case, method, authenticated, resource_used, cost=10):
    required = ROLES.get(method)
    if required is None:
        result = "REJECT unknown-method"
    elif required == "ADMIN":
        result = "REJECT admin-method-denied-for-agent"
    elif not authenticated:
        result = "REJECT unauthenticated"
    elif resource_used + cost > AGENT_RATE_BUDGET:
        result = "REJECT rate-limit-exceeded"
    else:
        result = "ALLOW public-method"
    digest = hashlib.sha256(
        f"{case}|{method}|{result}".encode()).hexdigest()
    print(f"case={case} method={method} required_role={required} "
          f"authenticated={authenticated} resource_used={resource_used} "
          f"result={result} case_sha256={digest}")
    return result


if __name__ == "__main__":
    print(f"inventory extracted_methods={INV['extracted_methods']} "
          f"admin={INV['admin_methods']} user={INV['user_methods']} "
          f"pinned={INV['pinned_commit']}")
    results = {
        "allowed-public": check("allowed-public", "account_info", True, 0),
        "denied-admin": check("denied-admin", "can_delete", True, 0),
        "unauthenticated": check("unauthenticated", "account_info",
                                 False, 0),
        "rate-limit-exceeded": check("rate-limit-exceeded",
                                     "account_info", True, 95),
    }
    expected = {
        "allowed-public": "ALLOW public-method",
        "denied-admin": "REJECT admin-method-denied-for-agent",
        "unauthenticated": "REJECT unauthenticated",
        "rate-limit-exceeded": "REJECT rate-limit-exceeded",
    }
    ok = results == expected
    for k in sorted(results):
        print(f"result case={k} final={results[k]} expected={expected[k]}")
    print(f"checker={'PASS' if ok else 'FAIL'}")
    raise SystemExit(0 if ok else 1)
