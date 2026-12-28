# Aspen Plus MCP 使用说明

对话里出现 `mcp__aspenplus__*` 工具，说明这个会话被挂载了 Aspen Plus MCP（只对选中的工作区）。
它通过 Windows 的 COM 接口驱动本机的 Aspen Plus（测试环境是 Aspen Plus V15）。

## 开工前必须确认

1. 本机是 **Windows 专业版**（家庭版 Aspen Plus 不支持，会报各种错），装了 Aspen Plus、许可正常。
   通常**不需要**提前手动打开 Aspen——工具会通过 COM 自己启动/连接；
   第一次启动可能慢一点。如果反复连不上，先手动打开 Aspen Plus 看能不能正常用。
2. **只拿副本试**：先把 `.bkp` / `.apw` 复制到一个临时目录，别对正式文件调 open / set / run / save。

## 基本流程（读、改参数、算、关）

1. 打开：`mcp__aspenplus__open_simulation`，参数 `{"filepath": "D:\\...\\副本.bkp", "use_enhanced": false}`
   - 路径用绝对路径（Windows 反斜杠在 JSON 里写成 `\\`，或者用 `/`）。
   - 只读值/改参数/运行/关闭，用基础模式（`use_enhanced` 不填或 `false`）就行，启动快。
   - `open_simulation` 会替换掉当前打开的那张图；换图前先 `close_simulation`。
2. 读值：`mcp__aspenplus__get_value`，参数 `{"path": "\\Data\\Streams\\S1\\Output\\TEMP_OUT\\MIXED\\MIXED"}`
   - 节点路径例子：
     - 物流温度：`\Data\Streams\S1\Output\TEMP_OUT\MIXED\MIXED`
     - 块输入参数：`\Data\Blocks\B1\Input\TEMP`
     - 组分流量：`\Data\Streams\S1\Output\MOLEFLOW\MIXED\WATER`
   - 路径不存在或拼错会报错；返回是 `Value at <path>: <值>`。
3. 改值：`mcp__aspenplus__set_value`，参数 `{"path": "\\Data\\Streams\\FEED\\Input\\TEMP", "value": 25.0}`
   - 改的是输入参数；改完要重新 `run_simulation` 结果才会更新。
4. 运行：`mcp__aspenplus__run_simulation`，无参数。
   - 会一直等到引擎算完才返回，可能要几十秒到几分钟（插件给这个工具设了 10 分钟超时）。
5. 关：`mcp__aspenplus__close_simulation`，无参数。一张图用完就关，再开下一张。

## 增强模式（改流程 / 另存）

- 要增删块、物流、连线，或要用 `save_simulation`，必须 `open_simulation` 时传 `"use_enhanced": true`。
- **坑**：上游在增强模式启动失败时会**静默退回基础模式**，打开那一步不会报错。之后调 `place_block` 等会报
  `Enhanced interface not available. Open file with use_enhanced=True`。所以用增强工具前先知道这一点。
- 支持的块类型：`Mixer`、`Heater`、`Flash2`、`Radfrac`、`DSTWU`、`RPLUG`、`RCSTR`、`RYIELD`。
- 例子：
  - `place_block`：`{"block_name": "MIX-01", "equipment_type": "Mixer"}`
  - `place_stream`：`{"stream_name": "S-1", "stream_type": "MATERIAL"}`（类型：MATERIAL / HEAT / WORK）
  - `connect_stream`：`{"block_name": "MIX-01", "stream_name": "S-1", "port_name": "IN1"}`
  - `delete_block`：`{"block_name": "MIX-01"}`
- 保存：`save_simulation` 不带参数会**存回当前文件**；带 `{"filename": "..."}` 是另存。
  **别不带文件名对正式文件调。**

## 常见报错

- `No Aspen Plus file is open` → 先 `open_simulation`。
- `Enhanced interface not available. Open file with use_enhanced=True` → 用 `use_enhanced: true` 重新打开。
- 连接 COM 的错（提到 `Apwn.Document` / `pywin32` 等）→ Aspen Plus 没装好、许可不对，或先手动打开 Aspen 试一次。
- 工具超时 → 仿真大或在算；先看 Aspen 是不是还在算，别重复点 `run_simulation`。

## 安全与验收

- 任何写操作（`set_value`、`place_*`、`delete_block`、`connect_stream`、`save_simulation`、`run_simulation`）
  只对副本做。
- 一次只改一处，改完读回来确认（`get_value`）。
- `close_simulation` 只是关闭当前文档/断开连接；Aspen 的进程可能还留在后台，需要时自己去任务管理器看。
- 这是测试版；验过基础模式打开 / 读值 / 关闭、增强模式打开后另存，其余操作
  （`run_simulation`、`set_value`、`place_*`、`delete_block`、`connect_stream` 等）先在副本上小步试。
