#!/usr/bin/env python3
"""AI 工程全栈环境体检（跨平台：Windows / Linux / macOS）。

用法:
    python check_ai_stack.py

按模块输出版本/可用性：系统、GPU、训练栈、推理部署栈、RAG 栈、演示栈、基础设施。
所有检测失败均不中断，以"未安装/未找到"标注。CLI 探测带超时，避免挂起。
"""
import importlib.util
import os
import platform
import shutil
import subprocess
import sys


def _fmt_ver(module_name: str) -> str:
    """导入模块返回版本号；未安装返回提示。"""
    try:
        mod = importlib.import_module(module_name)
        return str(getattr(mod, "__version__", "已安装(版本未知)"))
    except Exception as e:  # noqa: BLE001
        return f"未安装({e.__class__.__name__})"


def _cmd_first_line(cmd: str, *args: str) -> str:
    """执行 CLI 并返回第一行输出；异常/超时给出明确标记，不抛错。"""
    if shutil.which(cmd) is None:
        return "未找到"
    try:
        r = subprocess.run(
            [cmd, *args], capture_output=True, text=True, timeout=8, errors="replace"
        )
        full = ((r.stdout or "") + (r.stderr or "")).strip()
        lines = full.splitlines()
        if r.returncode != 0 or "Traceback" in full:
            return f"命令存在但执行异常(exit={r.returncode})"
        return lines[0][:120] if lines else f"exit={r.returncode}(无输出)"
    except subprocess.TimeoutExpired:
        return "探测超时(已跳过)"
    except Exception as e:  # noqa: BLE001
        return f"执行失败({e.__class__.__name__})"


def _gpu_info() -> list[str]:
    """torch 视角的 GPU 信息。"""
    if importlib.util.find_spec("torch") is None:
        return ["torch 未安装"]
    import torch

    if not torch.cuda.is_available():
        return [f"CUDA 不可用(torch={torch.__version__}, cuda={torch.version.cuda or 'N/A'})"]
    lines = [f"CUDA 可用(torch={torch.__version__}, cuda={torch.version.cuda})", f"GPU 数量: {torch.cuda.device_count()}"]
    for i in range(min(torch.cuda.device_count(), 4)):
        try:
            lines.append(f"  GPU[{i}]: {torch.cuda.get_device_name(i)}")
        except Exception:  # noqa: BLE001
            lines.append(f"  GPU[{i}]: 读取失败")
    return lines


def _section(title: str, items: list[tuple[str, str]]) -> None:
    """打印一个分组。"""
    print(f"\n[{title}]")
    for name, ver in items:
        print(f"  {name:<22} {ver}")


def main() -> int:
    print("=" * 66)
    print("AI 工程全栈环境体检")
    print("=" * 66)

    print(f"\n[系统]")
    print(f"  平台: {platform.platform()}")
    print(f"  Python: {sys.version.split()[0]}")

    print(f"\n[GPU]")
    for line in _gpu_info():
        print(f"  {line}")
    print(f"  nvidia-smi: {_cmd_first_line('nvidia-smi', '--query-gpu=name,memory.total,memory.free', '--format=csv,noheader,nounits')}")

    _section("训练栈", [
        ("ms-swift", _fmt_ver("swift")),
        ("axolotl", _fmt_ver("axolotl")),
        ("transformers", _fmt_ver("transformers")),
        ("peft", _fmt_ver("peft")),
        ("accelerate", _fmt_ver("accelerate")),
        ("trl", _fmt_ver("trl")),
        ("datasets", _fmt_ver("datasets")),
    ])

    _section("推理/部署栈", [
        ("torch", _fmt_ver("torch")),
        ("vllm", _fmt_ver("vllm")),
        ("fastapi", _fmt_ver("fastapi")),
        ("uvicorn", _fmt_ver("uvicorn")),
        ("openai", _fmt_ver("openai")),
        ("ollama CLI", _cmd_first_line("ollama", "--version")),
        ("llama-server", _cmd_first_line("llama-server", "--version")),
    ])

    _section("RAG 栈", [
        ("qdrant-client", _fmt_ver("qdrant_client")),
        ("chromadb", _fmt_ver("chromadb")),
        ("sentence-transformers", _fmt_ver("sentence_transformers")),
    ])

    _section("演示/后端", [
        ("gradio", _fmt_ver("gradio")),
        ("streamlit", _fmt_ver("streamlit")),
        ("pymongo", _fmt_ver("pymongo")),
    ])

    _section("基础设施", [
        ("docker CLI", _cmd_first_line("docker", "--version")),
        ("mongosh", _cmd_first_line("mongosh", "--version")),
        ("nginx", _cmd_first_line("nginx", "-v")),
    ])

    print(f"\n[磁盘(当前目录)]")
    try:
        usage = shutil.disk_usage(os.getcwd())
        gb = 1024**3
        print(f"  总量: {usage.total / gb:.0f} GB, 可用: {usage.free / gb:.0f} GB")
    except Exception as e:  # noqa: BLE001
        print(f"  读取失败({e.__class__.__name__})")

    print("\n[要点提示]")
    print("  - 未安装的模块按需 `pip install <包>`；vLLM 仅 Linux 可用。")
    print("  - GPU 不可用: 只能 CPU 推理/小模型微调, 高吞吐服务不可行。")
    print("  - 磁盘可用 < 20GB 时注意模型/数据集存放位置。")
    print("=" * 66)
    return 0


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")  # Windows 控制台 UTF-8
    except Exception:  # noqa: BLE001
        pass
    sys.exit(main())
