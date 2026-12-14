# 报错处理手册

> 总原则：**先要完整报错日志 + 环境版本（OS/Python/CUDA/torch）+ 复现命令**，读错误原文再处理，不猜测、不盲目重装。

## 1. 显存不足（CUDA out of memory）

- 训练：减小 `max_length`/`batch_size`/LoRA rank → 加大 `gradient_accumulation_steps` → 换 QLoRA/小模型 → 多卡/DeepSpeed。
- vLLM：调小 `--max-model-len`、`--max-num-seqs`，调低 `--gpu-memory-utilization`，或 `--enforce-eager`。
- Ollama/llama.cpp：`OLLAMA_NUM_PARALLEL=1`；llama.cpp 用 `-ngl` 控制 GPU 层数。
- 多模态：调小 `MAX_PIXELS` / `FPS_MAX_FRAMES`。

## 2. 模型/依赖下载失败、慢

- 默认源失败：重试一次；换镜像。
- HuggingFace 慢：`export HF_ENDPOINT=https://hf-mirror.com`（Linux/WSL）或 `$env:HF_ENDPOINT="https://hf-mirror.com"`（Windows）。
- ModelScope：`modelscope download --model <id>` 预下载到缓存。
- pip 慢：`pip config set global.index-url https://mirrors.aliyun.com/pypi/simple/`。
- SSL 证书报错：检查代理/证书，勿随意 `verify=False` 绕过。

## 3. Windows 限制速查

| 工具 | Windows | 替代 |
|---|---|---|
| vLLM | ❌ | Ollama / llama.cpp / ms-swift(transformers) / Herdsman |
| flash-attn | ⚠️ 需编译 | 预编译 wheel 或跳过（性能略降） |
| DeepSpeed | ⚠️ 受限 | 单卡 LoRA；多卡建议 WSL2/Linux |
| Ollama / llama.cpp / Gradio / FastAPI | ✅ | 直接用 |

## 4. GGUF 量化报错

- `convert_hf_to_gguf.py` 报模型类型不支持 → 确认模型是 HF 目录完整结构（config.json + safetensors）。
- 量化过程内存不足 → 用 `--outtype q8_0` 先转，再 `llama-quantize` 到 Q4_K_M（分两步省内存）。
- `llama-server` 启动失败 → 看日志是否缺 `--model`/路径不对；`-c` 上下文过大也会 OOM。

## 5. vLLM 常见问题

- 模型不支持：换 `--dtype` 或改 `--trust-remote-code`；或用 `--task` 指定（chat/embedding）。
- 显存：见第 1 节；多卡 `--tensor-parallel-size`。
- LoRA：`--enable-lora --lora-modules xxx=/path/to/adapter`（vLLM 需模型支持 LoRA）。

## 6. Ollama / Herdsman

- `ollama run` 拉取失败 → 检查网络/代理；`ollama pull` 重试；换 `OLLAMA_MODELS` 目录（磁盘空间）。
- 服务地址：Ollama 默认 `http://localhost:11434`，OpenAI 兼容端点 `http://localhost:11434/v1`。
- Herdsman：地址/端口以界面或官方文档为准，不假设；登录/模型下载失败先看官方文档与日志目录。

## 7. 向量库（Qdrant/Chroma）

- 连不上 Qdrant：确认 Docker 容器在跑（`docker ps`）、端口映射（`-p 6333:6333`）。
- 维度不一致：embedding 模型换了 → 集合向量维度不符 → 删集合重建或固定 embedding 模型版本。
- Chroma 锁文件错误：进程未正常退出 → 删除 `chroma.sqlite3` 旁锁文件后重启（先确认无进程占用）。

## 8. Docker / MongoDB

- 端口占用：`docker ps` 查容器；换 `-p 主机端口:容器端口`。
- MongoDB 鉴权失败：`mongodb://user:pass@host:27017/db?authSource=admin` 格式；确认账号建在哪个库。
- 容器日志：`docker logs -f <容器名>` 是第一手排错信息。

## 9. 通用排查序列

1. 完整贴报错（不要只贴最后一行）。
2. `python -V`、`nvidia-smi`、`pip show <关键包>` 或 `pip list` 关键项。
3. 最小复现：把命令参数砍到最小（最小编号数据、最小模型、单卡）看是否仍报错。
4. 修复后必须重跑验证；同类报错再次出现先查共同成因。
5. 涉及许可证/密钥的问题：脱敏后处理，不把 Token 写进日志或脚本。
