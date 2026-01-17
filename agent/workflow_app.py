import os

from agent import (
    WorkflowState,
    initialize_agent,
    decompose_query_node,
    check_cache_node,
    research_node,
    evaluate_quality_node,
    synthesize_response_node,
    route_after_cache_check,
    route_after_quality_evaluation,
)
from cashe.wrapper import SemanticCacheWrapper
from cashe.config import config
from agent import create_knowledge_base_from_texts
import logging

from langgraph.graph import StateGraph, END, START
from redisvl.utils.vectorize import HFTextVectorizer, OpenAITextVectorizer


logging.basicConfig(
    level=logging.INFO, format="%(asctime)s | %(levelname)s | %(message)s"
)
logger = logging.getLogger("agentic-workflow")

# embeddings = OpenAITextVectorizer()
#
# raw_docs = [
#     "Our premium support plan includes 24/7 phone support, priority email response within 2 hours, and dedicated account management. Premium support costs $49/month.",
#     "Account upgrade process: Go to Account Settings → Plan & Billing → Select Upgrade. Available plans: Basic $9/month, Pro $29/month, Enterprise $99/month.",
#     "API rate limits by plan: Free tier 100 requests/hour, Basic 1,000 requests/hour, Pro 10,000 requests/hour, Enterprise unlimited with fair-use policy.",
#     "Data export options: CSV, JSON, XML formats supported. Large exports (>1GB) may take up to 24 hours to process.",
#     "Third-party integrations: Native support for Slack, Microsoft Teams, Zoom, Salesforce, HubSpot. 200+ additional integrations available via Zapier.",
#     "Security features: SOC2 compliance, end-to-end encryption, GDPR compliance, SSO integration, audit logs, IP whitelisting.",
#     "Billing and payments: We accept all major credit cards, PayPal, and ACH transfers. Enterprise customers can pay by invoice with NET30 terms.",
#     "Account recovery: Use forgot password link, verify email, or contact support with account verification details. Response within 4 hours.",
# ]
#
# success, message, kb_index = create_knowledge_base_from_texts(
#     texts=raw_docs,
#     source_id="customer_support_docs",
#     redis_url="redis://localhost:6379",
#     skip_chunking=True
# )
#
# cache = SemanticCacheWrapper.from_config(config)
#
# initialize_agent(cache, kb_index, embeddings)
def build_workflow_app():
    workflow = StateGraph(WorkflowState)

    # Add nodes
    workflow.add_node("decompose_query", decompose_query_node)
    workflow.add_node("check_cache", check_cache_node)
    workflow.add_node("research", research_node)
    workflow.add_node("evaluate_quality", evaluate_quality_node)
    workflow.add_node("synthesize", synthesize_response_node)

    # Set entry point to decomposition node
    workflow.set_entry_point("decompose_query")

    # Add edges
    workflow.add_edge("decompose_query", "check_cache")
    workflow.add_conditional_edges(
        "check_cache",
        route_after_cache_check,
        {
            "research": "research",  # Go to research if cache misses
            "synthesize": "synthesize",  # Skip to synthesis if all cached
        },
    )
    workflow.add_edge("research", "evaluate_quality")
    workflow.add_conditional_edges(
        "evaluate_quality",
        route_after_quality_evaluation,
        {
            "research": "research",
            "synthesize": "synthesize",
        },
    )
    workflow.add_edge("synthesize", END)
    workflow_app = workflow.compile()
    return workflow_app

if __name__ == "__main__":
    workflow_app = build_workflow_app()
    png_bytes = workflow_app.get_graph().draw_mermaid_png()
    out_path = os.path.join(os.path.dirname(__file__), "workflow_graph.png")
    with open(out_path, "wb") as f:
        f.write(png_bytes)
    try:
        os.startfile(out_path)
    except Exception:
        print(f"Graph saved to: {out_path}")