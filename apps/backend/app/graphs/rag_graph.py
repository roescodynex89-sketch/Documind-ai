"""Build and compile the RAG StateGraph.

Topology (per spec §9):
  START -> validate_question -> embed_query -> retrieve
        -> [conditional: route_relevance]
            -> generate -> build_context -> generate_answer -> validate_answer -> END
            -> not_found -> END

Note on ordering: `build_context` runs *before* `generate_answer`, and the
answer node reads `state["context"]`. The naming `generate` in the router
maps to the `build_context` node so the edge label stays semantic.

Dependencies (db session, embedder, llm) are injected per-invocation via
`build_rag_graph(...).ainvoke(state, config={"configurable": {...}})`
is NOT used — instead we build the graph with bound deps per request.
See `chat_service` in Stage 8 for how the session is injected.
"""
from __future__ import annotations

import logging

from langgraph.graph import END, START, StateGraph

from app.graphs import nodes
from app.graphs.state import RAGState
from app.rag.embedding_service import EmbeddingService
from app.rag.retriever import Retriever

logger = logging.getLogger(__name__)


def build_rag_graph(
    *,
    embedder: EmbeddingService,
    retriever: Retriever,
    llm,
    db,
):
    """Compile a RAG graph with concrete dependencies bound.

    `llm` must be an async callable `(system_prompt, user_prompt) -> str`.
    `db` is an AsyncSession — the retrieve node closes over it.
    """
    builder = StateGraph(RAGState)

    # Nodes
    builder.add_node("validate_question", nodes.validate_question)
    builder.add_node("embed_query", nodes.make_embed_query_node(embedder))
    builder.add_node("retrieve", nodes.make_retrieve_node(retriever, db))
    builder.add_node("build_context", nodes.build_context_node)
    builder.add_node("generate_answer", nodes.make_generate_node(llm))
    builder.add_node("validate_answer", nodes.validate_answer)
    builder.add_node("not_found", nodes.not_found_node)

    # Linear prelude
    builder.add_edge(START, "validate_question")
    builder.add_edge("validate_question", "embed_query")
    builder.add_edge("embed_query", "retrieve")

    # Conditional branch after retrieval
    builder.add_conditional_edges(
        "retrieve",
        nodes.route_relevance,
        {"generate": "build_context", "not_found": "not_found"},
    )

    # Generate path
    builder.add_edge("build_context", "generate_answer")
    builder.add_edge("generate_answer", "validate_answer")
    builder.add_edge("validate_answer", END)

    # Not-found path
    builder.add_edge("not_found", END)

    return builder.compile()