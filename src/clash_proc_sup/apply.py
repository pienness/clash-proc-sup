from __future__ import annotations

from clash_proc_sup.core import ApplyPlan, ApplyRefusal, ClashSnapshot, plan_apply
from clash_proc_sup.store import SchemeStore


def result_to_dict(
    result: ApplyPlan | ApplyRefusal,
    applied: str | None = None,
) -> dict:
    """JSON-ready view of a plan or refusal. No live core."""
    if isinstance(result, ApplyRefusal):
        return {"ok": False, "reason": result.reason}
    payload: dict = {
        "ok": True,
        "process_rules": [list(pair) for pair in result.process_rules],
        "tun_excludes": sorted(result.tun_excludes),
        "close_process_names": sorted(result.close_process_names),
        "rows": [
            {
                "process_name": row.process_name,
                "bound_target": (
                    {"kind": row.bound_target.kind.value, "name": row.bound_target.name}
                    if row.bound_target is not None
                    else None
                ),
                "chain": list(row.chain) if row.chain is not None else None,
                "invalid": row.invalid,
                "running": row.running,
            }
            for row in result.rows
        ],
    }
    if applied is not None:
        payload["applied"] = applied
    return payload


def confirm_apply(
    store: SchemeStore,
    name: str,
    snapshot: ClashSnapshot,
    running: frozenset[str],
) -> ApplyPlan | ApplyRefusal:
    """Load a saved scheme, plan it, and record the name only if planning succeeds.

    Does not talk to a live mihomo core.
    """
    if not name:
        return ApplyRefusal("missing_scheme")
    scheme = store.load(name)
    result = plan_apply(scheme, snapshot, running)
    if isinstance(result, ApplyPlan):
        store.mark_applied(name)
    return result
