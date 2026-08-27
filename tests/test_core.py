from clash_proc_sup.core import (
    ApplyPlan,
    ApplyRefusal,
    ClashSnapshot,
    Connection,
    Scheme,
    Target,
    TargetKind,
    plan_apply,
)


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


def test_refuses_when_mode_is_not_rule():
    scheme = Scheme(
        name="work",
        bindings={"msedge.exe": Target(TargetKind.GROUP, "日本节点")},
    )
    result = plan_apply(scheme, _snapshot(mode="global"), frozenset({"msedge.exe"}))
    assert isinstance(result, ApplyRefusal)
    assert result.reason == "not_rule_mode"


def test_refuses_missing_scheme():
    result = plan_apply(None, _snapshot(), frozenset())
    assert isinstance(result, ApplyRefusal)
    assert result.reason == "missing_scheme"


def test_group_binding_becomes_process_rule_not_tun_exclude():
    scheme = Scheme(
        name="work",
        bindings={"msedge.exe": Target(TargetKind.GROUP, "日本节点")},
    )
    result = plan_apply(scheme, _snapshot(), frozenset({"msedge.exe"}))
    assert isinstance(result, ApplyPlan)
    assert result.process_rules == (("msedge.exe", "日本节点"),)
    assert result.tun_excludes == frozenset()
    assert "msedge.exe" in result.close_process_names


def test_node_binding_uses_the_node_name():
    scheme = Scheme(
        name="work",
        bindings={"msedge.exe": Target(TargetKind.NODE, "15 香港 3.79MB/s")},
    )
    result = plan_apply(scheme, _snapshot(), frozenset({"msedge.exe"}))
    assert isinstance(result, ApplyPlan)
    assert result.process_rules == (("msedge.exe", "15 香港 3.79MB/s"),)


def test_direct_is_direct_not_tun_exclude():
    scheme = Scheme(
        name="work",
        bindings={"chrome.exe": Target(TargetKind.DIRECT)},
    )
    result = plan_apply(scheme, _snapshot(), frozenset({"chrome.exe"}))
    assert isinstance(result, ApplyPlan)
    assert result.process_rules == (("chrome.exe", "DIRECT"),)
    assert result.tun_excludes == frozenset()


def test_system_handoff_is_tun_exclude_not_direct():
    scheme = Scheme(
        name="work",
        bindings={"ssh.exe": Target(TargetKind.SYSTEM)},
    )
    result = plan_apply(scheme, _snapshot(), frozenset({"ssh.exe"}))
    assert isinstance(result, ApplyPlan)
    assert result.process_rules == ()
    assert result.tun_excludes == frozenset({"ssh.exe"})
    assert "ssh.exe" in result.close_process_names


def test_processes_not_in_scheme_are_absent_from_the_plan():
    scheme = Scheme(
        name="work",
        bindings={"msedge.exe": Target(TargetKind.GROUP, "日本节点")},
    )
    conn = Connection(
        process_name="spotify.exe",
        host="audio.spotify.com",
        chain=("节点选择", "15 香港 3.79MB/s"),
    )
    result = plan_apply(
        scheme,
        _snapshot(connections=(conn,)),
        frozenset({"msedge.exe", "spotify.exe"}),
    )
    assert isinstance(result, ApplyPlan)
    assert result.process_rules == (("msedge.exe", "日本节点"),)
    assert "spotify.exe" not in result.close_process_names
    names_in_rules = {name for name, _ in result.process_rules}
    assert "spotify.exe" not in names_in_rules


def test_invalid_node_binding_is_skipped_and_flagged():
    scheme = Scheme(
        name="work",
        bindings={
            "msedge.exe": Target(TargetKind.GROUP, "日本节点"),
            "claude.exe": Target(TargetKind.NODE, "香港 3.79MB/s"),
        },
    )
    result = plan_apply(
        scheme,
        _snapshot(),
        frozenset({"msedge.exe", "claude.exe"}),
    )
    assert isinstance(result, ApplyPlan)
    assert result.process_rules == (("msedge.exe", "日本节点"),)
    assert "claude.exe" not in result.close_process_names
    claude = next(row for row in result.rows if row.process_name == "claude.exe")
    assert claude.invalid is True
    assert claude.bound_target == Target(TargetKind.NODE, "香港 3.79MB/s")
    edge = next(row for row in result.rows if row.process_name == "msedge.exe")
    assert edge.invalid is False


def test_rows_are_union_of_scheme_and_connection_processes():
    scheme = Scheme(
        name="work",
        bindings={"msedge.exe": Target(TargetKind.GROUP, "日本节点")},
    )
    conn = Connection(
        process_name="chrome.exe",
        host="www.google.com",
        chain=("节点选择",),
    )
    result = plan_apply(scheme, _snapshot(connections=(conn,)), frozenset())
    assert isinstance(result, ApplyPlan)
    names = {row.process_name for row in result.rows}
    assert names == {"msedge.exe", "chrome.exe"}
    chrome = next(row for row in result.rows if row.process_name == "chrome.exe")
    assert chrome.bound_target is None
    assert chrome.chain == ("节点选择",)


def test_system_handoff_row_has_no_chain_even_if_snapshot_has_connections():
    scheme = Scheme(
        name="work",
        bindings={"ssh.exe": Target(TargetKind.SYSTEM)},
    )
    conn = Connection(
        process_name="ssh.exe",
        host="hpc.example",
        chain=("节点选择",),
    )
    result = plan_apply(scheme, _snapshot(connections=(conn,)), frozenset({"ssh.exe"}))
    assert isinstance(result, ApplyPlan)
    ssh = next(row for row in result.rows if row.process_name == "ssh.exe")
    assert ssh.chain is None
    assert ssh.connections == ()
    assert ssh.bound_target == Target(TargetKind.SYSTEM)


def test_close_set_is_scheme_processes_whose_binding_is_applied():
    scheme = Scheme(
        name="work",
        bindings={
            "msedge.exe": Target(TargetKind.GROUP, "日本节点"),
            "chrome.exe": Target(TargetKind.DIRECT),
            "ssh.exe": Target(TargetKind.SYSTEM),
            "old.exe": Target(TargetKind.NODE, "gone"),
        },
    )
    result = plan_apply(scheme, _snapshot(), frozenset())
    assert isinstance(result, ApplyPlan)
    assert result.close_process_names == frozenset(
        {"msedge.exe", "chrome.exe", "ssh.exe"}
    )


def test_same_process_name_is_one_binding():
    scheme = Scheme(
        name="work",
        bindings={"python.exe": Target(TargetKind.DIRECT)},
    )
    result = plan_apply(scheme, _snapshot(), frozenset({"python.exe"}))
    assert isinstance(result, ApplyPlan)
    assert result.process_rules == (("python.exe", "DIRECT"),)
