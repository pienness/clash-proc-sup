from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum


class TargetKind(Enum):
    NODE = "node"
    GROUP = "group"
    DIRECT = "direct"
    SYSTEM = "system"


@dataclass(frozen=True)
class Target:
    kind: TargetKind
    name: str | None = None


@dataclass(frozen=True)
class Scheme:
    name: str
    bindings: dict[str, Target]


@dataclass(frozen=True)
class Connection:
    process_name: str
    host: str
    chain: tuple[str, ...]


@dataclass(frozen=True)
class ClashSnapshot:
    mode: str
    node_names: frozenset[str]
    group_names: frozenset[str]
    connections: tuple[Connection, ...] = ()
    tun_excludes: frozenset[str] = field(default_factory=frozenset)


@dataclass(frozen=True)
class ApplyRefusal:
    reason: str


@dataclass(frozen=True)
class PanelRow:
    process_name: str
    bound_target: Target | None
    chain: tuple[str, ...] | None
    invalid: bool
    connections: tuple[Connection, ...] = ()
    running: bool = False


@dataclass(frozen=True)
class ApplyPlan:
    process_rules: tuple[tuple[str, str], ...]
    tun_excludes: frozenset[str]
    close_process_names: frozenset[str]
    rows: tuple[PanelRow, ...]


def _target_is_valid(target: Target, snapshot: ClashSnapshot) -> bool:
    if target.kind is TargetKind.DIRECT or target.kind is TargetKind.SYSTEM:
        return True
    if target.kind is TargetKind.NODE:
        return target.name in snapshot.node_names
    if target.kind is TargetKind.GROUP:
        return target.name in snapshot.group_names
    return False


def plan_apply(
    scheme: Scheme | None,
    snapshot: ClashSnapshot,
    running: frozenset[str],
) -> ApplyPlan | ApplyRefusal:
    """Return an apply plan or a refusal. Never talks to a live core."""
    if scheme is None:
        return ApplyRefusal("missing_scheme")
    if snapshot.mode.lower() != "rule":
        return ApplyRefusal("not_rule_mode")

    process_rules: list[tuple[str, str]] = []
    tun_excludes: set[str] = set()
    close_process_names: set[str] = set()
    invalid_names: set[str] = set()

    for process_name, target in scheme.bindings.items():
        if not _target_is_valid(target, snapshot):
            invalid_names.add(process_name)
            continue
        if target.kind is TargetKind.SYSTEM:
            tun_excludes.add(process_name)
        elif target.kind is TargetKind.DIRECT:
            process_rules.append((process_name, "DIRECT"))
        else:
            process_rules.append((process_name, target.name or ""))
        close_process_names.add(process_name)

    connections_by_process: dict[str, list[Connection]] = {}
    for connection in snapshot.connections:
        connections_by_process.setdefault(connection.process_name, []).append(
            connection
        )

    row_names = set(scheme.bindings) | set(connections_by_process)
    rows: list[PanelRow] = []
    for process_name in sorted(row_names):
        bound = scheme.bindings.get(process_name)
        is_system = bound is not None and bound.kind is TargetKind.SYSTEM
        process_connections = tuple(connections_by_process.get(process_name, ()))
        if is_system:
            chain = None
            shown_connections: tuple[Connection, ...] = ()
        else:
            shown_connections = process_connections
            chain = process_connections[0].chain if process_connections else None
        rows.append(
            PanelRow(
                process_name=process_name,
                bound_target=bound,
                chain=chain,
                invalid=process_name in invalid_names,
                connections=shown_connections,
                running=process_name in running,
            )
        )

    return ApplyPlan(
        process_rules=tuple(process_rules),
        tun_excludes=frozenset(tun_excludes),
        close_process_names=frozenset(close_process_names),
        rows=tuple(rows),
    )
