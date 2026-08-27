from pathlib import Path

from clash_proc_sup.core import ClashSnapshot, Connection
from clash_proc_sup.snapshot import load_fixture, snapshot_from_dict


def test_snapshot_from_dict_builds_frozen_snapshot():
    snapshot = snapshot_from_dict(
        {
            "mode": "rule",
            "node_names": ["15 香港 3.79MB/s"],
            "group_names": ["日本节点", "节点选择"],
            "connections": [
                {
                    "process_name": "msedge.exe",
                    "host": "www.example.com",
                    "chain": ["节点选择", "15 香港 3.79MB/s"],
                }
            ],
            "tun_excludes": ["ssh.exe"],
        }
    )
    assert snapshot == ClashSnapshot(
        mode="rule",
        node_names=frozenset({"15 香港 3.79MB/s"}),
        group_names=frozenset({"日本节点", "节点选择"}),
        connections=(
            Connection(
                process_name="msedge.exe",
                host="www.example.com",
                chain=("节点选择", "15 香港 3.79MB/s"),
            ),
        ),
        tun_excludes=frozenset({"ssh.exe"}),
    )


def test_load_fixture_reads_snapshot_and_running(tmp_path: Path):
    path = tmp_path / "fixture.json"
    path.write_text(
        """
        {
          "mode": "rule",
          "node_names": ["n1"],
          "group_names": ["g1"],
          "connections": [],
          "tun_excludes": [],
          "running": ["msedge.exe", "chrome.exe"]
        }
        """,
        encoding="utf-8",
    )
    snapshot, running = load_fixture(path)
    assert snapshot.mode == "rule"
    assert snapshot.node_names == frozenset({"n1"})
    assert running == frozenset({"msedge.exe", "chrome.exe"})
