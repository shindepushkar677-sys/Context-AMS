from __future__ import annotations

from datetime import datetime
from enum import Enum
from typing import Literal
from uuid import uuid4

from pydantic import BaseModel, Field


class RelationType(str, Enum):
    related = "related"
    follows = "follows"
    contradicts = "contradicts"
    elaborates = "elaborates"


class MemoryNode(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid4()))
    content: str
    context_tags: list[str] = Field(default_factory=list)
    importance: float = 0.5
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    usage_frequency: int = 0
    embedding: list[float] = Field(default_factory=list)
    cluster_id: int | None = None


class MemoryEdge(BaseModel):
    source_id: str
    target_id: str
    relation: RelationType = RelationType.related
    weight: float = 1.0


class StoreMemoryRequest(BaseModel):
    content: str
    context_tags: list[str] = Field(default_factory=list)
    related_to: list[str] = Field(default_factory=list)


class StoreMemoryResponse(BaseModel):
    memory_id: str
    importance: float


class RetrieveMemoryRequest(BaseModel):
    query: str
    context_tags: list[str] = Field(default_factory=list)
    top_k: int = Field(default=5, ge=1, le=20)


class RetrievedMemory(BaseModel):
    id: str
    content: str
    context_tags: list[str]
    score: float
    importance: float
    usage_frequency: int


class RetrieveMemoryResponse(BaseModel):
    query: str
    memories: list[RetrievedMemory]
    explanation: str


class ForgetMemoryRequest(BaseModel):
    mode: Literal["all", "threshold"] = "threshold"
    threshold: float = Field(default=0.15, ge=0.0, le=1.0)


class ForgetMemoryResponse(BaseModel):
    removed_ids: list[str]
    downgraded_ids: list[str]


class GraphResponse(BaseModel):
    nodes: list[MemoryNode]
    edges: list[MemoryEdge]