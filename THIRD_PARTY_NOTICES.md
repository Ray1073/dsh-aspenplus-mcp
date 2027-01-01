# 第三方声明 / Third-party notices

本目录是 DSH 的外层插件，把上游 **AspenPlus MCP Server**（`aspenplus-mcp` 0.1.0）接进选定的 DSH 工作区。
本仓库的外层插件代码按 **GPL-3.0-only** 发布（全文见 [LICENSE](LICENSE)）。
下面这些是别人的东西，归各自作者，按各自的许可使用。

## 随仓库分发的上游源码：AspenPlus MCP Server 0.1.0

- 名称：aspenplus-mcp（AspenPlus MCP Server）
- 来源：<https://github.com/brack101/AspenPlus-MCP-Server>
- 快照：上游 `main` 分支，commit `20329e188b8fa06fef26f8537de276e37b408239`（2026-11-18）
- 位置：`aspenplus-mcp-main/`（上游 17 个文件都在：`src/`、`tests/`、`README.md`、`pyproject.toml`、`uv.lock`、`mcp-2.4.0-py3-none-any.whl` 等）
- 许可：上游 `pyproject.toml` 写 `license = {text = "MIT"}`，README 也写 MIT
  （"The code of this project is licensed under the MIT license."）；但仓库里目前**没有单独的 LICENSE 文件**。
  MIT 要求在副本里保留版权声明和许可声明；上游快照里没有可保留的 LICENSE 文件，这里如实注明来源与许可。
- 例外：`aspen_interface.py` 是另外夹带的第三方代码，**不在 MIT 范围内**，见下一节。
- 改动：外层包装 `index.js`、`client.js`、`aspen_server_entry.py`、`cordis.patch.yml`、`locale/`、`skills/`、`icon.svg` 是本仓库加的。
- 对上游客复制改了一处（2027-01-01）：`aspenplus-mcp-main/src/aspenplus_mcp/tools.py` 的 10 个
  `@mcp.tool(...)` 加了 `ToolAnnotations`（`readOnlyHint` / `destructiveHint` / `idempotentHint` /
  `openWorldHint` 都显式给布尔值，`openWorldHint` 均为 false），是按 M8ven 的质量建议补的提示注解。
  业务逻辑和其它上游文件没动。

## 上游里夹带的第三方代码：aspen_interface.py（不归 MIT，无正式许可文件）

- 文件：`aspenplus-mcp-main/src/aspenplus_mcp/aspen_interface.py`
- 来自：<https://github.com/YouMayCallMeJesus/AspenPlus-Python-Interface> 的 `CodeLibrary.py`
- 版本：2.1（按上游 `CITATION.cff`）；作者：Richard Wolfgang ten Hagen
- 上游 commit：`2f381f93371d9b774374f9374eb8c825ae9f56de`（2022-06-22，`CodeLibrary.py` 最后改动；
  到上游 `9a43c0e`（2026-08-14）仍相同）
- 改动：无，byte-identical，只改了文件名（含 CRLF 换行）
- SHA-256：`38f53b49ad419bf0c8cb45a81031bd78c06c74ad197a6cfe9c26762f1191e4c9`
- 许可：上游仓库**没有许可文件**。作者在 README 里的话（原文）：

  > Concerning licences and the freedom to use it: You are welcome to use it for any
  > project you have. If you start making significant money with it please email me.
  > For academic research you are ofcourse welcome to use it but please cite me.

- 学术引用（来自上游 `CITATION.cff`）：
  > ten Hagen, Richard Wolfgang. *AspenPlus Python Interface*, version 2.1, 2022.
  > https://github.com/YouMayCallMeJesus/AspenPlus-Python-Interface
- 上游 `README` 里还建议做学术研究时引用；文件头要求“改了它的话发邮件告诉作者”。我们没有改它。
- 更细的说明（含维护者注意：别改这个文件、它的副作用由 `aspen_wrapper.py` 的
  `_isolated_vendored_call()` 兜住）原样保留在 `aspenplus-mcp-main/THIRD_PARTY_NOTICES.md`。

## 运行时依赖（不随仓库分发，由 pip 安装）

下面是在测试环境 `.venv-aspen` 里读到的版本与许可（以各包自己的许可文件为准）：

| 包 | 版本（测试环境） | 许可 |
|---|---|---|
| mcp | 2.4.0 | MIT |
| pydantic | 2.14.4 | MIT |
| pywin32 | 312 | PSF License |
| numpy | 2.5.5 | BSD-3-Clause（另含 0BSD、MIT、Zlib、CC0-1.0 的部分） |
| starlette | 1.11.2 | BSD-3-Clause |
| uvicorn | 0.58.0 | BSD-3-Clause |
| anyio | 4.16.0 | MIT |
| httpx2 | 2.18.3 | BSD-3-Clause |
| sse-starlette | 5.0.0 | BSD-3-Clause |
| truststore | 0.10.5 | MIT |

上游快照里自带的 `mcp-2.4.0-py3-none-any.whl` 是 mcp 项目（MIT）构建的 wheel，原样保留。
传递依赖同样按各自的许可分发（安装时由 pip 拉取）；本仓库不包含这些依赖的代码。

## 其它说明

- 运行环境是 DeepSeek Harness（DSH）；本仓库不包含它的代码。
- **Aspen Plus 本体是商业软件**，不随本仓库分发，需要自己安装并拥有许可。
- 外层插件的结构（按 agent 作用域挂 MCP、按工作区挂载、随插件带 skill）沿用同作者的
  `dsh-autocad-mcp`；没有复制别家的代码。
