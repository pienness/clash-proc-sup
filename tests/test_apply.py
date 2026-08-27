from pathlib import Path

from clash_proc_sup.apply import confirm_apply
from clash_proc_sup.core import (
    ApplyPlan,
    ApplyRefusal,
    ClashSnapshot,
    Scheme,
    Target,
    TargetKind,
)
from clash_proc_sup.store import SchemeStore


def _snapshot(**kwargs) -> ClashSnapshot:
    defaults = dict(
        mode="rule",
        node_names=frozenset({"15 香港 3.79MB/s"}),
        group_names=frozenset({"日本节点", "节点选择"}),
        connections=(),
        tun_excludes=frozenset(),
    )
    defaults.update(kwargs)
    return ClashSnapshot(**defaults)


def _work_scheme() -> Scheme:
    return Scheme(
        name="work",
        bindings={
            "msedge.exe": Target(TargetKind.GROUP, "日本节点"),
            "chrome.exe": Target(TargetKind.DIRECT),
            "ssh.exe": Target(TargetKind.SYSTEM),
        },
    )


def test_confirm_apply_refuses_unsaved_scheme(tmp_path: Path):
    store = SchemeStore(tmp_path)
    result = confirm_apply(store, "work", _snapshot(), frozenset())
    assert isinstance(result, ApplyRefusal)
    assert result.reason == "missing_scheme"
    assert store.applied_name() is None


def test_confirm_apply_refuses_empty_name(tmp_path: Path):
    store = SchemeStore(tmp_path)
    store.save(_work_scheme())
    result = confirm_apply(store, "", _snapshot(), frozenset())
    assert isinstance(result, ApplyRefusal)
    assert result.reason == "missing_scheme"
    assert store.applied_name() is None


def test_confirm_apply_refuses_when_not_rule_and_does_not_mark(tmp_path: Path):
    store = SchemeStore(tmp_path)
    store.save(_work_scheme())
    result = confirm_apply(store, "work", _snapshot(mode="global"), frozenset())
    assert isinstance(result, ApplyRefusal)
    assert result.reason == "not_rule_mode"
    assert store.applied_name() is None


def test_confirm_apply_marks_applied_on_plan(tmp_path: Path):
    store = SchemeStore(tmp_path)
    store.save(_work_scheme())
    result = confirm_apply(store, "work", _snapshot(), frozenset({"msedge.exe"}))
    assert isinstance(result, ApplyPlan)
    assert result.process_rules == (
        ("msedge.exe", "日本节点"),
        ("chrome.exe", "DIRECT"),
    )
    assert result.tun_excludes == frozenset({"ssh.exe"})
    assert store.applied_name() == "work"


def test_confirm_apply_marks_applied_even_if_some_bindings_invalid(tmp_path: Path):
    store = SchemeStore(tmp_path)
    store.save(
        Scheme(
            name="work",
            bindings={
                "msedge.exe": Target(TargetKind.GROUP, "日本节点"),
                "old.exe": Target(TargetKind.NODE, "gone"),
            },
        )
    )
    result = confirm_apply(store, "work", _snapshot(), frozenset())
    assert isinstance(result, ApplyPlan)
    assert result.process_rules == (("msedge.exe", "日本节点"),)
    assert "old.exe" not in result.close_process_names
    old = next(row for row in result.rows if row.process_name == "old.exe")
    assert old.invalid is True
    assert store.applied_name() == "work"
