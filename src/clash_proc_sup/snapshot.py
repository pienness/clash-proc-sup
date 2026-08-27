from __future__ import annotations

import json
from pathlib import Path

from clash_proc_sup.core import ClashSnapshot, Connection


def snapshot_from_dict(data: dict) -> ClashSnapshot:
    """Build a ClashSnapshot from a synthetic JSON object. No live core."""
    connections = tuple(
        Connection(
            process_name=item["process_name"],
            host=item["host"],
            chain=tuple(item.get("chain", ())),
        )
        for item in data.get("connections", ())
    )
    return ClashSnapshot(
        mode=data["mode"],
        node_names=frozenset(data.get("node_names", ())),
        group_names=frozenset(data.get("group_names", ())),
        connections=connections,
        tun_excludes=frozenset(data.get("tun_excludes", ())),
    )


def load_fixture(path: Path) -> tuple[ClashSnapshot, frozenset[str]]:
    """Load a synthetic snapshot file. Optional `running` is not Clash state."""
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    running = frozenset(data.get("running", ()))
    return snapshot_from_dict(data), running
