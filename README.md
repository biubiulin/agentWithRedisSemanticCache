# agentWithRedisSemanticCache
面向深度检索与问答的 Agent 工作流，集成 Redis 语义缓存与向量检索，实现“拆问-查缓存-研究-质评-综合”全流程，提供可视化 Gradio DEMO 与可复用工具集。

---

## 核心功能
- **语义缓存（RedisVL）**：使用向量相似度缓存问答对，降低重复问题的 LLM 调用成本与时延（`cashe/wrapper.py`、`cashe/config.py`）。
- **Agent 工作流（LangGraph）**：
  - `decompose_query`：智能拆分用户问题（`agent/nodes.py`）。
  - `check_cache`：逐子问题命中缓存判断与置信度（`agent/nodes.py`）。
  - `research`：直接调用知识库检索工具，将检索结果注入 LLM Prompt（`agent/nodes.py`、`agent/tools.py`）。通过 `WorkflowState` 注入 `kb_index` 和 `embeddings`，避免全局变量问题。
  - `evaluate_quality`：结果质量打分与是否迭代研究（`agent/edges.py`）。
  - `synthesize`：综合多子问题答案生成最终回答（`agent/nodes.py`）。
- **知识库（Redis 搜索 + 向量检索）**：快速从文本/PDF/网页内容构建 KB 索引并查询（`agent/knowledge_base_utils.py`）。
- **可视化 DEMO**：一键启动 Gradio 前端体验完整流程（`agent/run_agent_demo.py`）。
- **辅助能力**：模糊匹配、交叉编码器评估、可视化对比、评测脚本（`cashe/fuzzy_cache.py`、`cashe/cross_encoder.py`、`cashe/evals.py`、`cashe/vis.py`）。

---

## 仓库结构
```
.
├─ agent/                         # Agent 工作流核心模块
│  ├─ __init__.py                 # 统一导出节点、边、初始化与 DEMO 启动
│  ├─ nodes.py                    # 工作流各节点：拆问/缓存检查/研究/质评/综合
│  ├─ edges.py                    # 条件路由与合格结果入缓存
│  ├─ tools.py                    # KB 语义检索工具（RedisVL 向量查询）
│  ├─ knowledge_base_utils.py     # 构建/管理 Redis 知识库索引
│  ├─ workflow_app.py             # 使用 LangGraph 构建工作流与图导出
│  ├─ demo.py                     # Gradio 界面封装（由 __init__ 引用）
│  ├─ run_agent_demo.py           # 启动 DEMO（注入语义缓存、KB、工具、节点）
│  ├─ env.example                 # 环境变量示例
│  └─ workflow_graph.png          # 工作流图（运行 workflow_app 生成）
│
├─ app/                           # 应用层模块（PDF/图片内容提取）
│  ├─ provider.py                 # Moonshot AI 文件内容提取服务
│  └─ config.py                   # 应用配置（API 密钥、模型配置等）
│
├─ cashe/                         # 语义缓存层模块
│  ├─ config.py                   # 语义缓存配置（阈值/TTL/索引名等）
│  ├─ wrapper.py                  # 统一封装 RedisVL 语义缓存
│  ├─ run_cache_demo.py           # 缓存 DEMO 脚本
│  ├─ fuzzy_cache.py              # 模糊检索相关
│  ├─ cross_encoder.py            # 交叉编码器重排/评估
│  ├─ llm_evaluator.py            # LLM 结果评估
│  ├─ evals.py                    # 评测脚本
│  ├─ vis.py                      # 可视化工具
│  ├─ faq_data_container.py       # FAQ 数据容器
│  └─ .env                        # 可选缓存模块专用环境
│
├─ examples/                      # 示例代码
│  └─ moonshot_image_example.py   # Moonshot 图片识别示例
│
├─ data/                          # 数据文件
│  ├─ faq_seed.csv                # FAQ 种子数据
│  └─ test_dataset.csv            # 测试数据集
│
├─ docker-compose.yml             # 一键启动 Redis 服务
├─ requirements.txt               # pip 安装依赖（与 pyproject 对应）
├─ pyproject.toml                 # 项目依赖与元信息（>= Python 3.9）
├─ AGENTS.md                      # AI Agent 开发指南
├─ Codebase Deployment Documentation.md  # 部署文档
└─ README.md                      # 项目说明文档
```

---

## 环境依赖
- Python 3.9+
- Redis 7+/8+（建议使用仓库内 `docker-compose.yml` 快速启动）
- 建议使用虚拟环境（venv/uv/conda 等）

### 安装依赖
- 方式一：pip
```bash
pip install -r requirements.txt
```
- 方式二：基于 `pyproject.toml`（如使用 uv/pip-tools 等）
```bash
# 使用 uv（推荐）
uv venv
uv pip install -r requirements.txt
# 或 uv pip install . 亦可按需解析 pyproject 依赖
```

### 环境变量
将 `agent/env.example` 复制为运行时可被 `python-dotenv` 发现的文件：
- 推荐路径一：项目根目录 `.env`
- 推荐路径二：`agent/.env`

关键变量（示例见 `agent/env.example`）：
- `TUZI_BASE_URL`、`TUZI_API_KEY`：与 OpenAI 兼容的推理 API（`ChatOpenAI` 使用）。
- `EMBD_MODEL`：文本向量模型名（如 `text-embedding-3-small`）。
- `TAVILY_API_KEY`：可选联网搜索。
- `REDIS_URL`：Redis 连接，默认 `redis://localhost:6379`。
- `CACHE_NAME`、`CACHE_DISTANCE_THRESHOLD`、`CACHE_TTL_SECONDS`：缓存配置。

注意：仓库内 `cashe/.env` 仅供缓存模块 DEMO 使用；主流程建议将环境放在根 `.env` 或 `agent/.env`，`agent/nodes.py` 通过 `find_dotenv()` 自动加载。

---

## 启动 Redis
```bash
docker compose up -d
# 端口：6379
```

---

## 运行 DEMO（Gradio）
`agent/run_agent_demo.py` 会：
- 从 `cashe/config.py` 创建语义缓存（`SemanticCacheWrapper.from_config(...)`）。
- 连接 Redis 并初始化 `KnowledgeBaseManager`。
- 初始化工具与节点，将缓存注入工作流。
- 构建 LangGraph 工作流并启动 Gradio，默认端口 7860。

运行方式：
```bash
python -m agent.run_agent_demo
# 或
python agent/run_agent_demo.py
```
浏览器访问 http://localhost:7860 体验。

---

## 工作流与编排
工作流定义见 `agent/workflow_app.py`：
- 入口：`decompose_query`
- 边：`check_cache → (research | synthesize)` 由 `route_after_cache_check()` 决定
- 质评后：`evaluate_quality → (research | synthesize)` 由 `route_after_quality_evaluation()` 决定

生成流程图（`agent/workflow_graph.png`）：
```bash
python agent/workflow_app.py
```

---

## 知识库（KB）构建与查询（编程接口）
`agent/knowledge_base_utils.py` 提供简洁接口：

```python
import os, redis
from agent.knowledge_base_utils import KnowledgeBaseManager

redis_client = redis.Redis.from_url(os.getenv("REDIS_URL", "redis://localhost:6379"), decode_responses=False)
kb_manager = KnowledgeBaseManager(redis_client)

# 从一段长文本或多段文本构建索引
success, msg, kb_index = kb_manager.create_knowledge_base(
    source_id="customer_support_docs",
    content=["文本段1", "文本段2"],  # 或者传入长字符串，并用 chunking 自动切分
    skip_chunking=True  # 传入列表时可跳过切分
)

# 结合工具进行检索（agent/tools.py）
from agent.tools import initialize_tools, search_knowledge_base
initialize_tools(kb_index, kb_manager.embeddings)
print(search_knowledge_base("退款流程", top_k=3))
```

### 直接工具调用示例（推荐）

相比 ReAct Agent 的不确定性，直接调用工具并将结果注入 Prompt 更加可控：

```python
from agent.tools import initialize_tools, search_knowledge_base
from langchain_openai import ChatOpenAI
from langchain.schema import HumanMessage
import os

# 初始化工具
initialize_tools(kb_index, kb_manager.embeddings)

# 直接调用工具查询
query = "这份文档的主要内容是什么？"
search_results = search_knowledge_base(query, top_k=3)

# 构造包含检索结果的 Prompt
full_prompt = f"""基于以下从知识库检索到的信息，回答问题。

检索到的信息：
{search_results}

问题：{query}

请根据检索到的信息回答，如果信息不足请说明。"""

# 直接调用 LLM
llm = ChatOpenAI(
    model="gpt-4.1-mini",
    temperature=0.2,
    api_key=os.getenv("TUZI_API_KEY"),
    base_url=os.getenv("TUZI_BASE_URL"),
)
response = llm.invoke([HumanMessage(content=full_prompt)])
print(response.content)
```

---

## 语义缓存（编程接口）
`cashe/wrapper.py` 封装了 RedisVL 语义缓存：

```python
from cashe.wrapper import SemanticCacheWrapper
from cashe.config import config

cache = SemanticCacheWrapper.from_config(config)

# 写入
cache.cache.store(prompt="如何升级账号?", response="进入设置-套餐与账单...", ttl_seconds=config.ttl_seconds)

# 检索（根据距离阈值判断命中与置信度）
hit, item = cache.retrieve("如何升级账号?", distance_threshold=config.distance_threshold)
```

---

## 组合使用（最小可运行片段）
```python
import os, redis
from cashe.wrapper import SemanticCacheWrapper
from cashe.config import config as cache_config
from agent import initialize_agent
from agent.workflow_app import build_workflow_app
from agent.knowledge_base_utils import KnowledgeBaseManager
from agent.tools import initialize_tools

# Redis & KB
redis_client = redis.Redis.from_url(os.getenv("REDIS_URL", "redis://localhost:6379"), decode_responses=False)
kb_manager = KnowledgeBaseManager(redis_client)
ok, _, kb_index = kb_manager.create_knowledge_base("kb-demo", ["这里是你的文档内容"], skip_chunking=True)

# 语义缓存
semantic_cache = SemanticCacheWrapper.from_config(cache_config)

# 初始化工具/节点
initialize_tools(kb_index, kb_manager.embeddings)
from agent.nodes import initialize_nodes
initialize_nodes(semantic_cache)

# 构建并调用工作流
workflow_app = build_workflow_app()
result = workflow_app.invoke({
    "original_query": "如何升级账号?",
    "sub_questions": [],
    "sub_answers": {},
    "cache_hits": {},
    "cache_confidences": {},
    "cache_enabled": True,
    "research_iterations": {},
    "max_research_iterations": 2,
    "research_quality_scores": {},
    "research_feedback": {},
    "current_research_strategy": {},
    "final_response": None,
    "execution_path": [],
    "active_sub_question": None,
    "metrics": __import__("agent").agent.initialize_metrics(),
    "timestamp": __import__("datetime").datetime.now().isoformat(),
    "comparison_mode": False,
    "llm_calls": {},
    "kb_index": kb_index,              # 注入知识库索引，避免全局变量问题
    "embeddings": kb_manager.embeddings,  # 注入 embeddings 实例
})
print(result.get("final_response"))
```

---

## 调试模式

系统提供全面的调试日志输出，帮助排查数据流问题（可通过终端直接查看）：

### 调试日志覆盖环节

1. **OCR 内容提取** (`agent/demo.py`)
   - 打印 PDF 提取的完整文本内容（前 3000 字符）
   - 确认 Moonshot API 是否正确提取文档内容

2. **文本分块详情** (`agent/knowledge_base_utils.py`)
   - 打印每个 chunk 的序号、长度和内容预览
   - 确认分块策略和 chunk 内容完整性

3. **知识库查询结果** (`agent/tools.py`)
   - 打印工具调用状态（kb_index/embeddings 是否初始化）
   - 打印向量检索返回的结果数量、相关度和内容预览
   - 确认是否成功检索到相关文档片段

4. **LLM Prompt 构造** (`agent/nodes.py`)
   - 打印最终传递给 LLM 的完整 Prompt
   - 确认知识库内容是否成功注入上下文

### 调试输出示例

```bash
================================================================================
DEBUG: OCR 提取的完整内容 (前 3000 字符):
================================================================================
[PDF 文本内容...]
================================================================================

================================================================================
DEBUG: 文本分块详情 (共 5 个 chunks):
================================================================================
--- Chunk 1/5 (长度: 4500 字符) ---
[chunk 内容...]
================================================================================

================================================================================
DEBUG: search_knowledge_base 工具被调用
  - 查询: 总结内容...
  - top_k: 3
  - kb_index: True
  - embeddings: True
================================================================================

================================================================================
DEBUG: 知识库查询结果 for '总结内容...'):
================================================================================
返回结果数量: 3
--- Result 1 (相关度: 0.892, 长度: 1500 字符) ---
[检索到的内容...]
================================================================================

================================================================================
DEBUG: 传递给 LLM 的完整 Prompt:
================================================================================
基于以下从知识库检索到的信息，回答问题。
检索到的信息：
[完整搜索结果]
问题：总结内容...
================================================================================
```

---

## 部署与运行建议
- **Redis**：生产环境建议持久化与监控，合理设置 `maxmemory`、淘汰策略与索引参数。
- **密钥安全**：不要将真实 API Key 提交到仓库；使用 `.env`/密钥管理服务。
- **模型与成本**：
  - `agent/nodes.py` 内通过 `ChatOpenAI` 使用 `TUZI_*` 变量；根据供应商与型号调整温度、tokens、成本。
  - 向量维度与模型需与 `knowledge_base_utils.py` 中 schema 保持一致（默认 1536）。
- **可视化与评测**：`cashe/vis.py`、`cashe/evals.py` 可用于对比缓存命中、时延与成本节省。

---

## 故障排查
- **Redis 连接失败**：确认 `docker compose up -d` 已启动，或检查 `REDIS_URL`。
- **API 调用失败**：检查 `TUZI_API_KEY`、`TUZI_BASE_URL`、`TAVILY_API_KEY` 是否正确，网络是否可达。
- **无检索结果**：确认 KB 已创建并写入，`knowledge_base_utils.py` 返回的 `kb_index` 非空。查看调试日志中的 **文本分块详情** 和 **知识库查询结果**。
- **缓存不命中**：调小 `CACHE_DISTANCE_THRESHOLD` 或确认 `store()` 是否写入成功。
- **LLM 回答"请提供内容"**：查看调试日志中的 **知识库查询结果**（确认是否检索到内容）和 **LLM Prompt 构造**（确认检索结果是否注入 Prompt）。
- **工具调用失败**：若提示 `BaseTool.__call__() got an unexpected keyword argument 'top_k'`，说明使用了旧版 `@tool` 装饰器调用方式，请改用 `search_knowledge_base(query, top_k=3)` 直接调用。

