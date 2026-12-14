# RAG 落地手册（Qdrant / Chroma）

> 目标：把私有文档接入 LLM 实现"基于资料的问答"。流程：文档解析 → 分块 → Embedding → 入库 → 检索 → 组装 → 生成。

## 1. 技术选型

| 决策点 | 推荐 | 说明 |
|---|---|---|
| 向量库 | Qdrant（生产）/ Chroma（原型） | Qdrant 支持过滤、payload、Docker 一键；Chroma 零依赖本地文件 |
| Embedding 模型 | 中文：BGE-M3 / bge-large-zh-v1.5；多语言混合：BGE-M3 | `sentence-transformers` 本地跑，`pip install sentence-transformers` |
| 生成模型 | 已部署的本地模型（ms-swift/Ollama/vLLM）或云 API | 与上文部署链路复用 |
| 重排序（可选） | bge-reranker / 交叉编码器 | 检索质量不够时加，代价是延迟 |

## 2. 最小落地骨架（Qdrant + FastAPI）

```bash
# 1) 启动 Qdrant（Docker）
docker run -d --name qdrant -p 6333:6333 -v qdrant_data:/qdrant/storage qdrant/qdrant

# 2) 安装依赖
pip install qdrant-client sentence-transformers fastapi uvicorn
```

```python
# rag_app.py —— 摄取 + 检索 + 生成（骨架）
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct
from sentence_transformers import SentenceTransformer
from openai import OpenAI

EMBED_MODEL = "BAAI/bge-large-zh-v1.5"   # 中文 embedding
COLLECTION = "docs"
encoder = SentenceTransformer(EMBED_MODEL)
client = QdrantClient(url="http://127.0.0.1:6333")
llm = OpenAI(base_url="http://127.0.0.1:8000/v1", api_key="EMPTY")  # 指向已部署模型

def embed(texts):  # 注意：bge 系列需要给 query 加"为这个句子生成表示以用于检索相关文章："前缀
    return encoder.encode(texts, normalize_embeddings=True).tolist()

def ingest(doc_id: str, chunks: list[str], metadata: list[dict]):
    """分块文本入库（首次需建集合）"""
    if not client.collection_exists(COLLECTION):
        client.create_collection(COLLECTION, vectors_config=VectorParams(
            size=encoder.get_sentence_embedding_dimension(), distance=Distance.COSINE))
    client.upsert(COLLECTION, points=[
        PointStruct(id=i, vector=v, payload={"doc_id": doc_id, "text": c, **m})
        for i, (c, m, v) in enumerate(zip(chunks, metadata, embed(chunks)))
    ])

def retrieve(query: str, top_k: int = 5) -> list[str]:
    """检索 top-k 文本"""
    hits = client.query_points(COLLECTION, query=embed([query])[0], limit=top_k).points
    return [h.payload["text"] for h in hits]

def ask(query: str) -> str:
    """检索 + 组装 prompt + 生成（带引用来源）"""
    ctx = retrieve(query)
    prompt = f"仅依据以下资料回答问题，资料中没有就说明不知道。\n\n资料：\n" + "\n".join(f"- {t}" for t in ctx) + f"\n\n问题：{query}"
    resp = llm.chat.completions.create(model="qwen", messages=[{"role": "user", "content": prompt}])
    return resp.choices[0].message.content
```

## 3. 分块策略（决定检索质量的关键）

| 策略 | 适用 | 建议参数 |
|---|---|---|
| 固定窗口 | 通用 | chunk_size 300–800 字符，overlap 50–100 |
| 语义/结构分块 | 论文、规范、Markdown/HTML | 按标题/段落边界切，保留元信息 |
| 父子分块 | 问答需长上下文 | 检索小块、喂给模型父块 |

原则：**先试固定窗口起步，检索命中率不达标再升级**。分块粒度与业务问题粒度匹配（问"条款细节"用小块，问"章节总结"用大块）。

## 4. 检索质量提升路径

1. 命中率低 → 换更强 embedding（BGE-M3）；检查分块是否太小/切断了语义。
2. 混入无关片段 → 加 reranker；提高 top_k 后重排。
3. 答案依赖元信息（日期/来源）→ 用 Qdrant payload filter（如 `must: [{key: "doc_id", match: {value: ...}}]`）。
4. 需要多轮追问 → 在检索 query 里带上对话历史改写后的最终问题（query rewrite）。
5. 表格/扫描件 → 先做 OCR/表格解析（如 PDF 提取 + 版面识别）再分块。

## 5. 评估（交付前必做）

| 指标 | 测法 |
|---|---|
| 检索命中率 | 准备 20–50 条带标准答案的问答对，看 top-5 是否包含答案所在 chunk |
| 答案忠实度 | 人工抽检：答案是否都能在检索到的资料中找到依据（防幻觉） |
| 端到端延迟 | 记录检索耗时 + 生成耗时，确认符合验收指标 |

## 6. 安全与合规

- 文档权限：向量库本身无权限体系，**敏感库要加网络隔离/鉴权**，不要裸跑在公网。
- 数据脱敏：入库前对身份证/手机号/密钥做脱敏或过滤。
- 许可证：文档与模型均确认可商用/可内部使用后再上线。
