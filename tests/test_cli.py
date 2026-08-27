import json
from pathlib import Path

from clash_proc_sup.cli import main

FIXTURES = Path(__file__).parent / "fixtures"
SCHEME_WORK = FIXTURES / "scheme-work.json"
SNAPSHOT_RULE = FIXTURES / "snapshot-rule.json"
SNAPSHOT_GLOBAL = FIXTURES / "snapshot-global.json"


def _save_work(store: Path) -> None:
    assert main(["scheme", "save", "--store", str(store), str(SCHEME_WORK)]) == 0


def test_scheme_list_empty(tmp_path: Path, capsys):
    code = main(["scheme", "list", "--store", str(tmp_path)])
    assert code == 0
    assert json.loads(capsys.readouterr().out) == {"schemes": [], "applied": None}


def test_scheme_save_then_list(tmp_path: Path, capsys):
    _save_work(tmp_path)
    capsys.readouterr()
    code = main(["scheme", "list", "--store", str(tmp_path)])
    assert code == 0
    assert json.loads(capsys.readouterr().out) == {
        "schemes": ["work"],
        "applied": None,
    }


def test_plan_does_not_mark_applied(tmp_path: Path, capsys):
    _save_work(tmp_path)
    capsys.readouterr()
    code = main(
        [
            "plan",
            "--store",
            str(tmp_path),
            "--scheme",
            "work",
            "--snapshot",
            str(SNAPSHOT_RULE),
        ]
    )
    assert code == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["ok"] is True
    assert ["msedge.exe", "日本节点"] in payload["process_rules"]
    assert ["chrome.exe", "DIRECT"] in payload["process_rules"]
    assert "ssh.exe" in payload["tun_excludes"]
    assert "spotify.exe" not in payload["close_process_names"]
    rows = {row["process_name"]: row for row in payload["rows"]}
    assert rows["ssh.exe"]["bound_target"]["kind"] == "system"
    assert rows["ssh.exe"]["chain"] is None
    assert rows["spotify.exe"]["bound_target"] is None
    assert rows["spotify.exe"]["chain"] == ["节点选择"]
    main(["scheme", "list", "--store", str(tmp_path)])
    listed = json.loads(capsys.readouterr().out)
    assert listed["applied"] is None


def test_apply_marks_applied(tmp_path: Path, capsys):
    _save_work(tmp_path)
    capsys.readouterr()
    code = main(
        [
            "apply",
            "--store",
            str(tmp_path),
            "--scheme",
            "work",
            "--snapshot",
            str(SNAPSHOT_RULE),
        ]
    )
    assert code == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["ok"] is True
    assert payload["applied"] == "work"
    main(["scheme", "list", "--store", str(tmp_path)])
    listed = json.loads(capsys.readouterr().out)
    assert listed["applied"] == "work"


def test_plan_missing_scheme_exits_nonzero(tmp_path: Path, capsys):
    code = main(
        [
            "plan",
            "--store",
            str(tmp_path),
            "--scheme",
            "work",
            "--snapshot",
            str(SNAPSHOT_RULE),
        ]
    )
    assert code == 2
    payload = json.loads(capsys.readouterr().out)
    assert payload == {"ok": False, "reason": "missing_scheme"}


def test_apply_missing_scheme_exits_nonzero(tmp_path: Path, capsys):
    code = main(
        [
            "apply",
            "--store",
            str(tmp_path),
            "--scheme",
            "work",
            "--snapshot",
            str(SNAPSHOT_RULE),
        ]
    )
    assert code == 2
    payload = json.loads(capsys.readouterr().out)
    assert payload == {"ok": False, "reason": "missing_scheme"}


def test_apply_global_mode_exits_nonzero(tmp_path: Path, capsys):
    _save_work(tmp_path)
    capsys.readouterr()
    code = main(
        [
            "apply",
            "--store",
            str(tmp_path),
            "--scheme",
            "work",
            "--snapshot",
            str(SNAPSHOT_GLOBAL),
        ]
    )
    assert code == 2
    payload = json.loads(capsys.readouterr().out)
    assert payload == {"ok": False, "reason": "not_rule_mode"}
    main(["scheme", "list", "--store", str(tmp_path)])
    listed = json.loads(capsys.readouterr().out)
    assert listed["applied"] is None
