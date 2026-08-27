**English** | [中文](README.zh.md)

# clash-proc-sup

A **process-routing** companion for Clash Verge Rev on Windows. The panel and tray title is 进程路由.

It shows running processes, which node (or Direct, or hand-off to the system) each one uses, and saves process → target mappings as named schemes you can apply. It does not own subscriptions, the core, TUN, or system proxy.

See [CONTEXT.md](./CONTEXT.md) for the glossary, [docs/adr](./docs/adr) for architecture decisions, and [docs/spec/v1.md](./docs/spec/v1.md) for the v1 spec.

## Status

This first cut is the **controller core** plus a scheme store and a CLI that plans/applies against **synthetic snapshot fixtures**. It does not read or patch a live mihomo/Verge process, TUN, or system proxy.

## Tests

Python 3.12+. From the repo root:

```text
python -m pip install -e ".[dev]"
python -m pytest
```

Fixtures live in `tests/fixtures/`. They are made-up Clash state (mode, node names, groups, connections), not a dump of a real machine.

## CLI (fixture only)

`--store` is required so the program writes only where you point it. `apply` records the last-applied scheme name in that store; it still does not talk to Clash.

```text
python -m clash_proc_sup scheme save --store %TEMP%\cps-store tests\fixtures\scheme-work.json
python -m clash_proc_sup scheme list --store %TEMP%\cps-store
python -m clash_proc_sup plan --store %TEMP%\cps-store --scheme work --snapshot tests\fixtures\snapshot-rule.json
python -m clash_proc_sup apply --store %TEMP%\cps-store --scheme work --snapshot tests\fixtures\snapshot-rule.json
```

`plan` / `apply` against `tests/fixtures/snapshot-global.json` refuse with `not_rule_mode`.
