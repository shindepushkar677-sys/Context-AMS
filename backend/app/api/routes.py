from __future__ import annotations

from pathlib import Path

from fastapi import APIRouter

from app.core.models import (
    ForgetMemoryRequest,
    ForgetMemoryResponse,
    RetrieveMemoryRequest,
    RetrieveMemoryResponse,
    StoreMemoryRequest,
    StoreMemoryResponse,
)
from app.services.memory_engine import MemoryEngine

router = APIRouter(tags=["memory"])
engine = MemoryEngine()


@router.post("/store_memory", response_model=StoreMemoryResponse)
async def store_memory(payload: StoreMemoryRequest) -> StoreMemoryResponse:
    node = engine.store_memory(
        content=payload.content,
        context_tags=payload.context_tags,
        related_to=payload.related_to,
    )
    return StoreMemoryResponse(memory_id=node.id, importance=node.importance)


@router.post("/retrieve_memory", response_model=RetrieveMemoryResponse)
async def retrieve_memory(payload: RetrieveMemoryRequest) -> RetrieveMemoryResponse:
    memories, explanation = engine.retrieve_memories(
        query=payload.query,
        context_tags=payload.context_tags,
        top_k=payload.top_k,
    )
    return RetrieveMemoryResponse(query=payload.query, memories=memories, explanation=explanation)


@router.get("/memory_graph")
async def memory_graph() -> dict:
    return engine.graph_payload()


@router.delete("/forget_memory", response_model=ForgetMemoryResponse)
async def forget_memory(payload: ForgetMemoryRequest) -> ForgetMemoryResponse:
    removed_ids, downgraded_ids = engine.forget_memories(
        threshold=payload.threshold,
        mode=payload.mode,
    )
    return ForgetMemoryResponse(removed_ids=removed_ids, downgraded_ids=downgraded_ids)


@router.post("/seed")
async def seed_memories() -> dict[str, int]:
    seed_path = Path(__file__).resolve().parents[2] / "scripts" / "sample_memories.json"
    if not seed_path.exists():
        return {"seeded": 0}

    import json

    items = json.loads(seed_path.read_text(encoding="utf-8"))
    engine.seed(items)
    return {"seeded": len(items)}