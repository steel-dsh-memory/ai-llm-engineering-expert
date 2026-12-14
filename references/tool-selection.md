# 工具选型矩阵与安装速查

> 原则：按任务需求选工具，不堆砌；版本与命令以官方文档为准（见 SKILL.md 底部链接）。
> 安装前先跑 `scripts/check_ai_stack.py` 看现状。

## 1. 微调/训练选型

| 场景 | 工具 | 理由 |
|---|---|---|
| 中文生态、多模态、想快速跑通 | **ms-swift** | 命令统一、模型/数据集内置、支持 LoRA/QLoRA/全参/DPO/GRPO；深操作见 `ms-swift-local-llm` 技能 |
| 英文生态、YAML 配置控 | **Axolotl** | `axolotl train xxx.yml`；支持 LoRA/QLoRA/FFT/FSDP2/RLHF(beta) |
| 需要编程级控制/研究 | **Transformers + PEFT + accelerate** | 手动 Trainer/自定义训练循环 |
| 偏好优化 DPO/GRPO | **TRL**（`DPOTrainer`/`GRPOTrainer`）或 ms-swift | TRL 为事实标准；GRPO 需 vLLM 参与 rollout（Linux） |

安装：
```bash
pip install 'ms-swift[all]' -U          # ms-swift 全量
pip install axolotl                     # Axolotl（GPU 环境建议按官方文档加 extras）
pip install transformers peft accelerate trl
```

## 2. 推理部署选型

| 场景 | 工具 | 说明 |
|---|---|---|
| 最高吞吐/多 LoRA/生产 | **vLLM**（仅 Linux） | `vllm serve <model> --served-model-name xxx --port 8000`；OpenAI 兼容 |
| 一键本地、低门槛 | **Ollama** | `ollama pull qwen3:4b && ollama run qwen3:4b`；OpenAI 兼容端点 `/v1` |
| 模型市场+本地全家桶 | **Herdsman（牧马人）** | Flowy 出品的本地模型管理/推理平台（详见下节） |
| CPU/小显存、GGUF | **llama.cpp** | `llama-server -m model.gguf -c 8192 --port 8080`，OpenAI 兼容 |
| 自定义 API/鉴权/流式 | **FastAPI + uvicorn** | 自研接口，内部再调上述任一后端 |

Windows 注意：vLLM 不支持 Windows；Windows 上用 Ollama / llama.cpp / Herdsman / ms-swift(transformers 后端)。

## 3. Herdsman（牧马人本地推理引擎）要点

- 定位：本地 AI 模型**全生命周期管理**平台（模型下载/安装/启动/管理），面向普通用户也开放 API。
- 关键能力：模型市场一键部署（Qwen、DeepSeek、GLM、Llama 等几十种）；llama.cpp 等运行时后端；提供 **OpenAI 兼容 API（Chat/Embeddings/Images）**；Token Router 可把本地模型接入 ChatGPT/Codex 等客户端；支持上下文长度/思考模式/性能模式调节。
- 安装：免安装版，官网 flowyaipc.cn/ai-engine（或 docs.flowyaipc.cn 文档）下载，双击启动，微信扫码/邮箱登录。
- 与 Ollama 的关系：定位相似（Ollama 偏开发者 CLI，Herdsman 偏图形化+模型市场+Token Router）。
- 工程接入：优先用 OpenAI SDK 指向 Herdsman 提供的 base_url（具体地址/端口**以 Herdsman 界面显示或官方文档为准**，不要假设端口）。

## 4. phpstudypro（小皮面板）——按需启用

**启用条件（规则 1）**：仅当用户明确要"把 AI 模型部署成网站"且需要 Web 环境面板时才用；否则不提及。

要点（基于官网 xp.cn 与小皮面板公开用法）：
- 下载安装小皮面板 → 启动 WNMP（Nginx+MySQL+PHP）或 WAMP（Apache）。
- **创建网站**：面板"网站"→"创建网站"，设置域名（本地可用 `xxx.test` + hosts 映射）、根目录、端口。
- **伪静态**：ThinkPHP 等框架用 Nginx 规则：
  ```nginx
  location / {
      if (!-e $request_filename) { rewrite ^(.*)$ /index.php?s=$1 last; }
  }
  ```
  或通用 `try_files $uri $uri/ /index.php?$query_string;`
- **AI 服务反代**（最常见场景）：AI 后端是独立服务（FastAPI/uvicorn 或 vLLM/Ollama 在 8000 端口），用 Nginx `proxy_pass` 把网站域名转发过去：
  ```nginx
  location / {
      proxy_pass http://127.0.0.1:8000;
      proxy_set_header Host $host;
      proxy_set_header X-Real-IP $remote_addr;
      proxy_buffering off;            # 流式输出必须关缓冲
      proxy_read_timeout 300s;        # 长生成任务
  }
  ```
- SSL/HTTPS：面板可申请/导入证书并开启强制 HTTPS。
- 注意：Apache 与 Nginx 不能同时开启；改配置后需重启对应服务。

## 5. 向量库选型

| 工具 | 适用 | 部署 |
|---|---|---|
| **Qdrant** | 生产级、中等以上规模 | `docker run -p 6333:6333 qdrant/qdrant`（REST 6333 / gRPC 6334）；Python 客户端 `pip install qdrant-client` |
| **Chroma** | 原型/本地单机 | `pip install chromadb`，`PersistentClient(path=...)` 落盘本地 |

Embedding 选型：中文场景本地首选 **BGE-M3 / bge-large-zh**（`sentence-transformers` 加载）；云 API 用 OpenAI/阿里等 embedding 接口。中文检索不要默认用英文 embedding 模型。

## 6. 演示与数据库

- **Gradio**：`pip install gradio`；`gr.ChatInterface(fn)` 最快出聊天 Demo。
- **Streamlit**：数据/报表型演示。
- **MongoDB**：`docker run -p 27017:27017 mongo`；Python 用 `pymongo`；连接串 `mongodb://user:pass@host:27017/db`（生产必须鉴权，勿用裸实例）。
- **MySQL**：面板（phpstudy）或 `docker run -p 3306:3306 -e MYSQL_ROOT_PASSWORD=xxx mysql:8`。

## 7. 运维按需栈（仅需要时启用）

Docker（容器化）/ Nginx（反代/负载）/ 监控（Prometheus+Grafana 或自建）/ 限流（网关或中间件）/ 鉴权（API Key/JWT）/ K8s（多服务编排）。
