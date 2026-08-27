from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from clash_proc_sup.apply import confirm_apply, result_to_dict
from clash_proc_sup.core import plan_apply
from clash_proc_sup.snapshot import load_fixture
from clash_proc_sup.store import SchemeStore, scheme_from_dict


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="clash-proc-sup",
        description="Process-routing companion for Clash Verge Rev (synthetic apply in v1).",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    scheme = sub.add_parser("scheme", help="List or save named schemes")
    scheme_sub = scheme.add_subparsers(dest="scheme_command", required=True)
    scheme_list = scheme_sub.add_parser("list", help="List saved scheme names")
    scheme_list.add_argument("--store", required=True, type=Path)
    scheme_save = scheme_sub.add_parser("save", help="Save a scheme JSON file into the store")
    scheme_save.add_argument("--store", required=True, type=Path)
    scheme_save.add_argument("path", type=Path)

    plan = sub.add_parser("plan", help="Dry-run a saved scheme against a snapshot fixture")
    plan.add_argument("--store", required=True, type=Path)
    plan.add_argument("--scheme", required=True)
    plan.add_argument("--snapshot", required=True, type=Path)

    apply_cmd = sub.add_parser(
        "apply",
        help="Confirm-apply a saved scheme against a snapshot fixture (does not patch a live core)",
    )
    apply_cmd.add_argument("--store", required=True, type=Path)
    apply_cmd.add_argument("--scheme", required=True)
    apply_cmd.add_argument("--snapshot", required=True, type=Path)
    return parser


def _print_json(payload: dict) -> None:
    sys.stdout.write(json.dumps(payload, ensure_ascii=False, indent=2) + "\n")


def main(argv: list[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    if args.command == "scheme" and args.scheme_command == "list":
        store = SchemeStore(args.store)
        _print_json({"schemes": store.list_names(), "applied": store.applied_name()})
        return 0
    if args.command == "scheme" and args.scheme_command == "save":
        store = SchemeStore(args.store)
        data = json.loads(Path(args.path).read_text(encoding="utf-8"))
        scheme = scheme_from_dict(data)
        store.save(scheme)
        _print_json({"saved": scheme.name})
        return 0
    if args.command == "plan":
        store = SchemeStore(args.store)
        snapshot, running = load_fixture(args.snapshot)
        result = plan_apply(store.load(args.scheme), snapshot, running)
        payload = result_to_dict(result)
        _print_json(payload)
        return 0 if payload.get("ok") else 2
    if args.command == "apply":
        store = SchemeStore(args.store)
        snapshot, running = load_fixture(args.snapshot)
        result = confirm_apply(store, args.scheme, snapshot, running)
        payload = result_to_dict(result, applied=store.applied_name())
        _print_json(payload)
        return 0 if payload.get("ok") else 2
    return 1
