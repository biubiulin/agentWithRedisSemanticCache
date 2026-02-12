"""
Research tools for the deep research agent workflow.

This module contains the tools used by the research agent to search
the knowledge base and gather information.
"""

import logging
import numpy as np
from typing import Any

from langchain_openai import ChatOpenAI
from redisvl.utils.vectorize import OpenAITextVectorizer
from redisvl.query import VectorQuery

# Configure logger
logger = logging.getLogger("agentic-workflow")

# Global variables that will be set by the notebook
kb_index = None
embeddings = None


def initialize_tools(
    knowledge_base_index: Any, openai_embeddings: OpenAITextVectorizer
):
    """
    Initialize the tools with required dependencies.

    Args:
        knowledge_base_index: Redis search index for the knowledge base
        openai_embeddings: OpenAI embeddings instance
    """
    global kb_index, embeddings
    kb_index = knowledge_base_index
    embeddings = openai_embeddings


def search_knowledge_base(query: str, top_k: int = 3) -> str:
    """
    Search the Redis knowledge base for relevant information.

    This tool performs semantic vector search through the Redis knowledge base
    to find the most relevant information for answering user questions.

    Args:
        query: The search query
        top_k: Number of top results to return

    Returns:
        Formatted search results with relevance scores
    """
    # DEBUG: 打印工具调用入口
    print("\n" + "=" * 80)
    print(f"DEBUG: search_knowledge_base 工具被调用")
    print(f"  - 查询: {query}")
    print(f"  - top_k: {top_k}")
    print(f"  - kb_index: {kb_index is not None}")
    print(f"  - embeddings: {embeddings is not None}")
    print("=" * 80)

    if not kb_index or not embeddings:
        error_msg = "Error: Knowledge base not initialized. Please call initialize_tools() first."
        print(f"❌ 工具调用失败: {error_msg}")
        return error_msg

    logger.info(
        f"🔍 Using search_knowledge_base tool for query: '{query}' (top_k={top_k})"
    )

    try:
        # Generate query embedding
        query_vector = embeddings.embed(query)

        # Perform vector search
        search_query = VectorQuery(
            vector=query_vector,
            vector_field_name="content_vector",
            return_fields=["content", "vector_distance"],
            num_results=top_k,
        )

        results = kb_index.query(search_query)

        # DEBUG: 打印查询结果
        print("\n" + "=" * 80)
        print(f"DEBUG: 知识库查询结果 for '{query[:100]}...'):")
        print("=" * 80)
        print(f"返回结果数量: {len(results) if results else 0}")
        if not results:
            print("⚠️  没有找到相关结果!")
        else:
            for i, result in enumerate(results, 1):
                relevance = 1.0 - float(result["vector_distance"])
                content = result["content"]
                preview = content[:400] if len(content) > 400 else content
                print(
                    f"\n--- Result {i} (相关度: {relevance:.3f}, 长度: {len(content)} 字符) ---"
                )
                print(preview)
                if len(content) > 400:
                    print(f"... (还有 {len(content) - 400} 字符)")
        print("=" * 80 + "\n")

        if not results:
            return f"No relevant information found for query: {query}"

        # Format results with relevance scores
        formatted_results = []
        for i, result in enumerate(results, 1):
            relevance = 1.0 - float(result["vector_distance"])
            formatted_results.append(
                f"Result {i} (relevance: {relevance:.3f}):\n{result['content']}"
            )

        return "\n\n".join(formatted_results)

    except Exception as e:
        return f"Error searching knowledge base: {str(e)}"
