# ai-llm-engineering-expert

Author: Steel

An unofficial community skill. It follows the common `SKILL.md` skill-folder layout and is designed for DeepSeek Harness (DSH), Doubao, and the work-task mode of Doubao Work. It is not affiliated with, sponsored, certified, or endorsed by ByteDance, Doubao, or Doubao Work.

A DeepSeek Harness (DSH) skill for end-to-end AI / LLM engineering work: training, fine-tuning, alignment, quantization, serving, RAG, demos, and website deployment.

## Disclaimer

"ByteDance", "Doubao", "Doubao Work", and related marks are the property of their respective owners. This project describes technical compatibility only, subject to compliance with applicable service terms and laws.

## Compatibility

- DeepSeek Harness (DSH): installed and loaded in the local DSH desktop environment (2026-12-15); helper scripts executed successfully. Install as a native skill (see Installation).
- Doubao, and the work-task mode of Doubao Work: designed for the common `SKILL.md` + `scripts/` + `references/` skill-folder layout. Not yet verified in a live Doubao client. The client import entry and skill behavior may change between versions; this is not a guarantee that a particular build accepts the folder.

Compatibility here refers only to the skill-folder layout. This project does not modify clients, bypass permissions, authentication or review, access private APIs, or share login sessions. A GitHub repository is not a marketplace listing; an official marketplace listing would be a separate process subject to the platform's developer, review, privacy and licensing rules.

## What it covers

- Training, fine-tuning and alignment (SFT, RLHF / DPO / GRPO) with ms-swift, Axolotl, or Transformers + PEFT / TRL
- Quantization and GGUF conversion with llama.cpp
- Inference and serving with vLLM, Ollama, Herdsman, or FastAPI
- Retrieval-augmented generation with Qdrant / Chroma
- Demo apps with Gradio / Streamlit
- Website deployment with Nginx reverse proxy (and phpstudypro when explicitly needed)
- A fixed workflow: confirm requirements → compare options → execute step by step → verify → state risks and rollback

## Contents

| Path | Purpose |
|---|---|
| `SKILL.md` | The skill definition: workflow, decision rules, output template, and hard constraints |
| `references/tool-selection.md` | Tool selection matrix and installation commands |
| `references/rag-playbook.md` | RAG handbook: stores, embeddings, ingestion, retrieval, evaluation |
| `references/troubleshooting.md` | Troubleshooting handbook: VRAM, downloads, Windows/Linux, quantization, serving, vector stores, Docker |
| `scripts/check_ai_stack.py` | Environment survey for the AI stack |
| `LICENSE` | GNU General Public License v3.0 full text |
| `NOTICE` | Attribution notice |

## Installation

1. Copy this directory into your DSH skills directory:
   - Windows: `%USERPROFILE%\.dsh\skills\ai-llm-engineering-expert`
   - Linux / macOS: `$DSH_HOME/skills/ai-llm-engineering-expert` (default `~/.dsh/skills/ai-llm-engineering-expert`)
2. Restart DSH or reload its skill catalog so the new skill is picked up.

The skill loads its `SKILL.md` by name; keep the directory name and file layout unchanged.

For Doubao and the work-task mode of Doubao Work: extract the archive and import the skill folder through the client's local skill import entry, if the client version provides it. Refresh the skill list or start a new chat if it is not picked up.

## Usage

Invoke it by name or ask an LLM-engineering question. Example prompts:

- "Use ai-llm-engineering-expert to plan a QLoRA fine-tune of a 4B model on one 16 GB GPU."
- "Compare vLLM and Ollama for serving this quantized model."
- "Build a RAG service with Qdrant and FastAPI, then verify it."

The helper scripts are standard-library Python and exit without side effects; they only report what is installed. Python 3.10+ is required for the scripts as written.

## Related skill

The deeper ms-swift workflow lives in a separate skill, `ms-swift-local-llm`. It is not bundled in this repository; install it separately if needed.

## License

GNU General Public License v3.0 (GPL-3.0-only) — see [LICENSE](LICENSE) and [NOTICE](NOTICE).

Copyright (C) 2026 Steel.

You may use, modify and redistribute this work. If you distribute a modified version, you must release it under the same license and provide the corresponding source.

Third-party tools, trademarks and documents referenced by this skill are not included here and remain subject to their own licenses and terms. No third-party source code is included in this repository.

---

## 中文补充

兼容状态：

- DeepSeek Harness（DSH）：已在本地 DSH 桌面环境安装并加载（2026-12-15），辅助脚本实测可运行；按原生技能安装。
- 豆包、豆包工作（Doubao Work）的工作任务模式：按常见技能文件夹结构（SKILL.md + scripts/ + references/）做结构适配，尚未在对应客户端实测；客户端导入入口与行为可能随版本变化，不保证某一版本可用。

本项目只打包本地技能文件夹：不修改客户端，不绕过权限、认证或审核，不访问私有接口，不共享登录态。GitHub 开源与官方市场上架是两种分发场景；官方市场上架需另行满足平台的开发者、审核、隐私与许可要求。

免责声明：本项目是第三方非官方扩展，与字节跳动、豆包或豆包工作不存在隶属、赞助、认证或背书关系；“豆包”“豆包工作” 及相关标识归各自权利人所有。本项目仅在遵守相关服务协议和适用法律的前提下，说明技术兼容性。

DSH 技能 `ai-llm-engineering-expert`，覆盖 AI 大模型从训练 / 微调 / 对齐、量化、推理部署、RAG、演示应用到网站上线与运维的全链路，并强制走「确认需求 → 方案对比 → 分步执行 → 验证 → 风险与回滚」流程。

目录内容：

- `SKILL.md`：技能定义、工作流、输出模板与硬约束
- `references/`：工具选型矩阵、RAG 落地手册、报错排查手册
- `scripts/check_ai_stack.py`：AI 全栈环境体检脚本（只用标准库）
- `LICENSE` / `NOTICE`：GPL-3.0 许可证全文与版权声明

安装：DSH 把整个目录复制到 `%USERPROFILE%\.dsh\skills\ai-llm-engineering-expert`（或 `$DSH_HOME/skills/ai-llm-engineering-expert`），重启或刷新 DSH 技能目录后生效；豆包 / 豆包工作的工作任务模式：解压后通过客户端提供的本地技能导入入口导入技能文件夹（若该版本提供）。目录名和文件结构不要改。

本技能引用的第三方工具、商标和文档不在本仓库内，仍受其各自许可证与条款约束。

许可：GNU General Public License v3.0（GPL-3.0-only），见 `LICENSE`；版权归 Steel 所有（© 2026 Steel）。分发修改版时须沿用同一许可证并提供对应源码。
