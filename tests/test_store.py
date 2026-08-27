from pathlib import Path

from clash_proc_sup.core import Scheme, Target, TargetKind
from clash_proc_sup.store import SchemeStore


def _work_scheme() -> Scheme:
    return Scheme(
        name="work",
        bindings={
            "msedge.exe": Target(TargetKind.GROUP, "日本节点"),
            "chrome.exe": Target(TargetKind.DIRECT),
            "ssh.exe": Target(TargetKind.SYSTEM),
            "claude.exe": Target(TargetKind.NODE, "15 香港 3.79MB/s"),
        },
    )


def test_save_then_load_roundtrip(tmp_path: Path):
    store = SchemeStore(tmp_path)
    store.save(_work_scheme())
    loaded = store.load("work")
    assert loaded == _work_scheme()


def test_load_missing_returns_none(tmp_path: Path):
    store = SchemeStore(tmp_path)
    assert store.load("work") is None


def test_list_names_is_saved_scheme_names(tmp_path: Path):
    store = SchemeStore(tmp_path)
    store.save(_work_scheme())
    store.save(Scheme(name="home", bindings={}))
    assert store.list_names() == ["home", "work"]


def test_applied_name_starts_empty(tmp_path: Path):
    store = SchemeStore(tmp_path)
    assert store.applied_name() is None


def test_mark_applied_persists_the_name(tmp_path: Path):
    store = SchemeStore(tmp_path)
    store.save(_work_scheme())
    store.mark_applied("work")
    assert SchemeStore(tmp_path).applied_name() == "work"
