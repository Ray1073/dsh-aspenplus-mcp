# 安装说明（给别人测试用）

这是一个 DSH 插件：在选定工作区的会话里，把 Aspen Plus MCP 的工具（`mcp__aspenplus__*`，10 个）挂进来。
仓库：<https://github.com/Ray1073/dsh-aspenplus-mcp>（还没发布；发布后地址不变）

它通过 Windows 的 COM 接口连本机 Aspen Plus。**只在 Windows 上用**，要求 **DSH 0.4.0 系列**——
现在只有 0.4.0-rc.1（package.json 里 `engines.dsh` 是 `^0.4.0-rc.1`；这个范围也收以后的 0.4.0 正式版和 0.4.x）。

**测试环境**：Windows 11 专业版 64 位 + DSH 0.4.0-rc.1 + Aspen Plus V15。其它版本没测过。
**系统要求**：Windows 家庭版不行——Aspen Plus 不支持家庭版，会出各种报错；要用 Windows 专业版。

> ⚠️ **测试中，稳定性未知。** 先拿一份**副本**流程试；`set_value` 会改输入参数，`run_simulation` 会跑引擎，
> `save_simulation` 会写回文件（不带文件名时写回当前文件）。别对正式流程用。

## 1. 把文件夹放好

把整个 `dsh-aspenplus-mcp` 文件夹放成 **某个工作区目录的下一层**：

```
<你的工作区>\
  dsh-aspenplus-mcp\        ← 整个文件夹搬进来
    package.json
    index.js
    client.js
    aspen_server_entry.py
    ...
```

**默认只挂在「插件目录的上一级」这个工作区里**（所以上面就是 `<你的工作区>`）。
放别处也行——装好后到插件页的「设置 → 工作区挂载」里勾你要的工作区。

## 2. 自己建 Python 环境

`.venv-aspen` 不要直接拷别人的（里面记着对方机器的路径），在自己机器上重建：

```powershell
cd <...>\dsh-aspenplus-mcp
Remove-Item .\.venv-aspen -Recurse -Force -ErrorAction SilentlyContinue   # 收到的那份删掉

# 用 DSH 自带的 Python（或你自己的 Python 3.10+）
& "$env:USERPROFILE\.dsh\dsh-runtimes\dsh-primary-runtime\dependencies\python\python.exe" -m venv .venv-aspen

# 1) 先装自带的 mcp 2.4.0 wheel（离线）；2) 再装 aspenplus-mcp 本体（可编辑，-e）
.\.venv-aspen\Scripts\python.exe -m pip install .\aspenplus-mcp-main\mcp-2.4.0-py3-none-any.whl
.\.venv-aspen\Scripts\python.exe -m pip install -e .\aspenplus-mcp-main
```

会联网装 pydantic、pywin32、numpy 等，等几分钟。验一下：

```powershell
.\.venv-aspen\Scripts\python.exe -c "import mcp, aspenplus_mcp, win32com, numpy; print(aspenplus_mcp.__file__); print(mcp.__version__ if hasattr(mcp,'__version__') else 'mcp ok')"
```

应打印 `...\aspenplus-mcp-main\src\aspenplus_mcp\__init__.py`。
**注意**：这套环境里的 mcp 是 2.x，**不能**和 AutoCAD 插件的 `.venv-cad`（mcp 1.x）混用，两套分开。

## 3. 装进 DSH

1. 打开 DSH → 侧栏 **插件** → **添加插件** → 本地目录 → 选 `dsh-aspenplus-mcp`（有 `package.json` 的那层）→ 安装 → 启用。
2. 在插件页里打开 **Aspen Plus 流程模拟** → **设置** 标签 → 「工作区挂载」：勾你要挂的工作区 → **保存**。
   （默认是插件目录的上一级；勾选保存后约 1 秒会重载。）
3. 该工作区的会话里，约 1 秒后会出现 10 个工具：
   `mcp__aspenplus__open_simulation` / `run_simulation` / `get_value` / `set_value` / `close_simulation` /
   `place_block` / `delete_block` / `place_stream` / `connect_stream` / `save_simulation`。
   没选的其它工作区看不到、也不占上下文。

## 4. 怎么试

1. 本机装好 Aspen Plus（测试环境是 V15）；不需要先手动打开 Aspen，工具会走 COM 自己连。
2. 把课设/自己的流程复制一份到临时目录，比如 `D:\temp\aspen-test\test.bkp`。
3. 在会话里（或直接调工具）：
   - `open_simulation` `{"filepath": "D:\\temp\\aspen-test\\test.bkp"}`（基础模式）
   - `get_value` `{"path": "\\Data\\Streams\\S1\\Output\\TEMP_OUT\\MIXED\\MIXED"}`（按你自己的物流名改）
   - `close_simulation`
4. 要改流程（增删块/物流/连线、另存），`open_simulation` 传 `use_enhanced: true`。
   增强模式启动失败时上游会**静默退回基础模式**，之后 `place_block` 等会报
   `Enhanced interface not available. Open file with use_enhanced=True`。

## 能试什么、别碰什么

- **只拿副本试**。`set_value` 改输入、`run_simulation` 跑引擎（可能很久）、`save_simulation` 写文件。
- 验过的：工具挂载、基础模式打开 / 读值 / 关闭、增强模式打开后另存。
- 没验过的：`run_simulation`、`set_value`、增删块 / 物流 / 连线（`place_block` 等）——先小步试。
- 一张图用完先 `close_simulation` 再开下一张。

## 出问题先看

- 工具没出现：插件启用了没？「设置 → 工作区挂载」勾对没？会话的工作目录是不是在那个工作区里？
  在插件页停用再启用一下 = 重载。
- 第一次调工具卡住不回：启动壳 `aspen_server_entry.py` 没被用上（`index.js` 默认会带上它）。
  这是 Windows 上「有线程等 stdin 时导入 numpy 卡死」的规避，别删它、也别改 mcp.args 去掉它。
- 连不上 Aspen / 报 COM 错：先在资源管理器或开始菜单手动打开 Aspen Plus，看本机 Aspen 和许可是否正常；
  再不行看上游 README 或发日志来。
- 报 `No Aspen Plus file is open`：还没 `open_simulation`，或已经关了。

## 卸载

插件页里卸载 `dsh-aspenplus-mcp`，然后删掉这个文件夹即可（`.venv-aspen` 也可一起删）。
