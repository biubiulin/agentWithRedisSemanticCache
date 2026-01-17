import os
import redis
from cashe.wrapper import SemanticCacheWrapper
from cashe.config import config as cache_config
from agent import launch_demo, initialize_agent
from agent.knowledge_base_utils import KnowledgeBaseManager
from agent.tools import initialize_tools
from agent.nodes import initialize_nodes  # 用于将 cache 注入节点
from agent.workflow_app import build_workflow_app


workflow_app = build_workflow_app()

if __name__ == "__main__":
    # 0) start docker: docker compose up -d
    # 1) 准备语义缓存
    semantic_cache = SemanticCacheWrapper.from_config(cache_config)

    # 2) 连接 Redis 并初始化知识库管理器（用于 DEMO 的 URL 内容 -> KB）
    redis_client = redis.Redis.from_url(os.getenv("REDIS_URL", "redis://localhost:6379"), decode_responses=False)
    kb_manager = KnowledgeBaseManager(redis_client)

    # 3) 初始化工具依赖（在加载 URL 后，会用实际的 kb_index 重新初始化）
    initialize_tools(None, kb_manager.embeddings)

    # 4) 将缓存注入节点（Agent 工作流的节点里需要 cache）
    initialize_nodes(semantic_cache)

    assert workflow_app is not None, "请先构建 workflow_app（LangGraph 图）再运行 DEMO。"
    # 5) 启动 Gradio DEMO（会自动读取 TAVILY_API_KEY，或在命令行交互输入）
    launch_demo(workflow_app, semantic_cache, server_port=7860, share=False)