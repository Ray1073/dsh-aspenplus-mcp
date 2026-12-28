"""Aspen Plus MCP 启动壳：在 MCP 开始等 stdin 之前预加载模块，规避 Windows 上
「有线程阻塞等 stdin 时导入 numpy C 扩展卡死」的问题（和 CAD 插件的启动壳同一个思路）。

用法：python aspen_server_entry.py
（不修改 aspenplus-mcp 上游源码；import 的是 .venv-aspen 里可编辑安装的那份）

注意：故意不预加载 aspenplus_mcp.aspen_interface —— 它一导入就会
win32.gencache.EnsureDispatch("Apwn.Document")，在还没用到增强模式时就把 COM 连接拉起来。
numpy、win32com 这些重依赖在这里先导掉，之后它再导入时只剩纯 Python 的包内代码。
"""
import importlib
import pkgutil
import sys
import time

_T0 = time.time()


def log(msg: str) -> None:
    print("[aspen-entry %.1fs] %s" % (time.time() - _T0, msg), file=sys.stderr, flush=True)


def main() -> None:
    import aspenplus_mcp

    # 1) 包内模块先导一遍（aspen_interface 除外，见文件头）。
    names = sorted(
        m.name for m in pkgutil.walk_packages(aspenplus_mcp.__path__, prefix="aspenplus_mcp.")
        if not m.name.endswith(".__main__")
    )
    failed = []
    skipped = []
    for name in names:
        if name.endswith(".aspen_interface"):
            skipped.append(name)
            continue
        try:
            importlib.import_module(name)
        except Exception as exc:  # noqa: BLE001
            failed.append((name, repr(exc)))
    log("preloaded %d modules, %d failed, %d deferred" % (len(names) - len(failed) - len(skipped), len(failed), len(skipped)))
    for name, exc in failed:
        log("preload fail: %s -> %s" % (name, exc[:200]))

    # 2) 常用重依赖也顺手导入（有些是延迟导入的）。
    for extra in ("numpy", "win32com.client", "win32api", "win32con", "pydantic", "anyio", "httpx", "starlette"):
        try:
            importlib.import_module(extra)
        except Exception as exc:  # noqa: BLE001
            log("extra fail: %s -> %s" % (extra, exc))

    # 3) 按正常方式进入 MCP stdio 服务。
    from aspenplus_mcp.server import run

    run()


if __name__ == "__main__":
    main()
