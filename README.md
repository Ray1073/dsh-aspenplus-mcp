> ⚠️ **测试中，稳定性未知。** 这是第一版，只适合拿来试；别拿正式流程 / 重要数据用。

# Aspen Plus 流程模拟

[![M8ven Score](https://m8ven.ai/badge/mcp/ray1073-dsh-aspenplus-mcp-eyvyvd?v=26cc7eeb58795d84cc4af8aef7467e18)](https://m8ven.ai/mcp/ray1073/dsh-aspenplus-mcp?s=readme)

把 Aspen Plus MCP（aspenplus-mcp 0.1.0）接进选定的 DSH 工作区。

- 在选定工作区（默认 = 插件目录的上一级）或它下面的目录里工作的会话，会在自己的作用域里挂上 MCP 客户端，露出 10 个工具：`mcp__aspenplus__open_simulation`、`run_simulation`、`get_value`、`set_value`、`close_simulation`、`place_block`、`delete_block`、`place_stream`、`connect_stream`、`save_simulation`。
- 没选中的工作区不挂载，所以看不到这些工具、也不占它们的上下文。
- 一个会话一个独立的 MCP 进程；会话关掉 / agent 换了就自动卸掉。
- 要挂载哪些工作区，在 **插件页 → 这个插件 → 设置 → 工作区挂载** 里勾。
- 插件不写死机器路径，整个目录搬走也能用。

安装步骤看 [INSTALL.md](INSTALL.md)。

## 测试环境

- **Windows 11 专业版** 64 位 + **DSH 0.4.0-rc.1**（目前只有这个版本；`engines.dsh` 是 `^0.4.0-rc.1`）
- **Aspen Plus V15**（上游通过 Windows COM 接口连 Aspen）
- Python 3.12；上游 aspenplus-mcp 0.1.0；MCP 2.4.0

其它 Windows / Aspen Plus / DSH 版本没有测过。使用前本机要装好 Aspen Plus 并拥有许可。

> ⚠️ **Windows 家庭版不行**：Aspen Plus 不支持家庭版，会出各种报错；要用 Windows 专业版。

## 怎么用

1. 先把要试的流程复制一份**副本**（`.bkp` / `.apw`）。
2. 在挂了插件的工作区里开一个会话，等大约 1 秒工具挂上；让 agent 调 `mcp__aspenplus__open_simulation`（传副本的绝对路径）。
3. 常用：`get_value` 读值、`set_value` 改输入参数、`run_simulation` 重算、`close_simulation` 关闭。
4. 增删块/物流/连线、另存要用**增强模式**：`open_simulation` 时 `use_enhanced: true`。

更细的 agent 使用说明随插件带了一份 skill，叫 `aspenplus-mcp`。

## 注意

- **只拿副本试**：`set_value` 会改输入、`run_simulation` 会跑引擎、`save_simulation` 会写回文件（不带文件名时存回当前文件）。
- 增强模式启动失败时，上游会**静默退回基础模式**；之后 `place_block` 等会报 “Enhanced interface not available”。要改流程时留意。
- 一个 MCP 进程同一时间只开一张图；换图先 `close_simulation`。
- 工具超时设了 10 分钟（仿真可能要跑很久）。
- 目前测过：工具挂载、基础模式打开 / 读值 / 关闭、增强模式打开后另存。
  没验过：`run_simulation`、`set_value`、增删块 / 物流 / 连线（`place_block` 等）。

## 底下是什么

- `index.js`：会话插件。每秒扫一眼 `ctx.agents.list()`，对工作目录在目标目录的 agent 调 `agent.ctx.plugin(mcp-client, 配置)`；离开就卸。还带一个 `/dsh-aspenplus-mcp/settings` 小接口给设置页用。
- `client.js`：插件页「设置」里的「工作区挂载」小节（`plugins.bundle.settings`）。
- `cordis.patch.yml`：一行 Host 插件 + 非路径配置（serverName、超时…）。
- `aspen_server_entry.py`：启动壳，在 MCP 开始等 stdin 前先导入包内模块和 numpy、win32com 等重依赖——Windows 上「有线程阻塞等 stdin 时导入 numpy C 扩展会卡死」。故意不预加载 `aspen_interface`：它一导入就会去 COM 连 Aspen。
- `skills\aspenplus-mcp\SKILL.md`：随插件带的使用说明（skill）。`index.js` 在挂 MCP 客户端的同一个 agent 作用域里 `ctx.skills.register(...)` 它，跟客户端一起挂、一起卸——没挂上的工区连这份 skill 都看不到。
- `.venv-aspen`、`aspenplus-mcp-main`：插件自带的 Python 环境（mcp 2.4.0）和上游源码（安装时按 INSTALL 重建）。

## 想停 / 卸载

在插件页停用或卸载 `dsh-aspenplus-mcp`。

## 许可

Copyright (C) 2026 Ray1073

本仓库按 **GPL-3.0-only** 发布，全文见 [LICENSE](LICENSE)。
随仓库分发的第三方源码（aspenplus-mcp 0.1.0：上游标 MIT；其中夹带的 `aspen_interface.py` 不归 MIT，
没有正式许可文件，只有作者的可用声明）和运行时依赖的许可说明见
[THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)。

## 致谢

- [brack101/AspenPlus-MCP-Server](https://github.com/brack101/AspenPlus-MCP-Server)（MIT）的作者与贡献者：本插件封装并随仓库分发其源码 0.1.0。
- [YouMayCallMeJesus/AspenPlus-Python-Interface](https://github.com/YouMayCallMeJesus/AspenPlus-Python-Interface)：上游夹带的 `aspen_interface.py` 来自该项目，作者 Richard Wolfgang ten Hagen。
- 完整来源、版本与改动记录见 [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)。
