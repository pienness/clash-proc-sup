[English](README.md) | **中文**

# clash-proc-sup

Windows 上旁路于 Clash Verge Rev 的**进程路由**控制器。面板和托盘标题是「进程路由」。

看见正在运行的进程、看见它走哪个节点或直连或交给系统，并把「进程 → 目标」保存成可热切换的方案。不管订阅、内核、TUN、系统代理。

术语见 [CONTEXT.md](./CONTEXT.md)。架构见 [docs/adr](./docs/adr)。v1 spec 见 [docs/spec/v1.md](./docs/spec/v1.md)。

## 现状

这一版是**控制器核心**、方案存储，以及用**合成快照夹具**做 plan/apply 的 CLI。它不会读取或改写正在运行的 mihomo/Verge、TUN 或系统代理。

## 测试

Python 3.12+。在仓库根目录：

```text
python -m pip install -e ".[dev]"
python -m pytest
```

夹具在 `tests/fixtures/`。那是编出来的 Clash 状态（模式、节点名、策略组、连接），不是某台真机的导出。

## CLI（仅夹具）

必须给 `--store`，程序只往你指定的目录写。`apply` 会在该目录记下已应用方案名；仍然不会连 Clash。

```text
python -m clash_proc_sup scheme save --store %TEMP%\cps-store tests\fixtures\scheme-work.json
python -m clash_proc_sup scheme list --store %TEMP%\cps-store
python -m clash_proc_sup plan --store %TEMP%\cps-store --scheme work --snapshot tests\fixtures\snapshot-rule.json
python -m clash_proc_sup apply --store %TEMP%\cps-store --scheme work --snapshot tests\fixtures\snapshot-rule.json
```

对 `tests/fixtures/snapshot-global.json` 做 `plan` / `apply` 会以 `not_rule_mode` 拒绝。
