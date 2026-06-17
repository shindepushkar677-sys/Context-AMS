from __future__ import annotations

from collections import defaultdict
from datetime import datetime
from typing import Any

import numpy as np

from app.core.config import FORGETTING_LAMBDA, USE_FAISS
from app.core.models import MemoryEdge, MemoryNode, RelationType, RetrievedMemory
from app.services.embedding_service import EmbeddingService
from app.services.utils import cosine_similarity, jaccard_overlap, recency_weight

try:
    import faiss  # type: ignore
except Exception:  # pragma: no cover
    faiss = None


class MemoryEngine:
    def __init__(self) -> None:
        self.embedding_service = EmbeddingService()
        self.nodes: dict[str, MemoryNode] = {}
        self.edges: list[MemoryEdge] = []
        self._index = None
        self._node_order: list[str] = []

    def store_memory(self, content: str, context_tags: list[str], related_to: list[str]) -> MemoryNode:
        embedding = self.embedding_service.embed(content)
        node = MemoryNode(
            content=content,
            context_tags=context_tags,
            embedding=embedding.tolist(),
            importance=0.55,
        )
        self.nodes[node.id] = node

        for source_id in related_to:
            if source_id in self.nodes:
                self.edges.append(
                    MemoryEdge(
                        source_id=source_id,
                        target_id=node.id,
                        relation=RelationType.related,
                        weight=1.0,
                    )
                )

        self._rebuild_index()
        self._assign_clusters()
        return node

    def retrieve_memories(self, query: str, context_tags: list[str], top_k: int = 5) -> tuple[list[RetrievedMemory], str]:
        if not self.nodes:
            return [], "No memories available yet."

        query_vec = self.embedding_service.embed(query)
        candidate_ids, semantic_scores = self._semantic_search(query_vec, top_k=max(top_k * 3, top_k))

        scored_results: list[RetrievedMemory] = []
        for idx, memory_id in enumerate(candidate_ids):
            node = self.nodes[memory_id]
            context_score = jaccard_overlap(node.context_tags, context_tags)
            recency_score = recency_weight(node.timestamp)
            frequency_score = min(node.usage_frequency / 10.0, 1.0)
            semantic_score = float(semantic_scores[idx])

            blended_score = (
                0.45 * semantic_score
                + 0.25 * context_score
                + 0.15 * recency_score
                + 0.15 * node.importance
            )

            scored_results.append(
                RetrievedMemory(
                    id=node.id,
                    content=node.content,
                    context_tags=node.context_tags,
                    score=round(blended_score, 4),
                    importance=round(node.importance, 4),
                    usage_frequency=node.usage_frequency,
                )
            )

            # Importance scoring uses frequency, recency, and contextual relevance.
            node.usage_frequency += 1
            node.importance = self._update_importance(
                node=node,
                contextual_relevance=context_score,
                recency_signal=recency_score,
                frequency_signal=frequency_score,
            )

        ranked = sorted(scored_results, key=lambda m: m.score, reverse=True)[:top_k]
        explanation = f"This response was based on {len(ranked)} memories with strongest semantic and contextual alignment."
        return ranked, explanation

    def forget_memories(self, threshold: float = 0.15, mode: str = "threshold") -> tuple[list[str], list[str]]:
        removed_ids: list[str] = []
        downgraded_ids: list[str] = []

        now = datetime.utcnow()
        for node in list(self.nodes.values()):
            age_hours = max((now - node.timestamp).total_seconds() / 3600.0, 0.0)
            adaptive_lambda = FORGETTING_LAMBDA / (1.0 + node.usage_frequency)
            decayed_importance = node.importance * np.exp(-adaptive_lambda * age_hours)
            node.importance = float(decayed_importance)

            if mode == "all":
                removed_ids.append(node.id)
                del self.nodes[node.id]
            elif node.importance < threshold / 2:
                removed_ids.append(node.id)
                del self.nodes[node.id]
            elif node.importance < threshold:
                downgraded_ids.append(node.id)
                node.content = f"[fading-memory] {node.content}"

        if removed_ids:
            self.edges = [
                edge for edge in self.edges if edge.source_id not in removed_ids and edge.target_id not in removed_ids
            ]

        self._rebuild_index()
        self._assign_clusters()
        return removed_ids, downgraded_ids

    def graph_payload(self) -> dict[str, Any]:
        decaying = [
            node for node in self.nodes.values() if node.importance < 0.2 and node.usage_frequency < 3
        ]
        most_used = sorted(self.nodes.values(), key=lambda n: n.usage_frequency, reverse=True)[:5]

        return {
            "nodes": [node.model_dump() for node in self.nodes.values()],
            "edges": [edge.model_dump() for edge in self.edges],
            "insights": {
                "total_memories": len(self.nodes),
                "most_used": [node.model_dump() for node in most_used],
                "decaying_memories": [node.model_dump() for node in decaying],
                "cluster_summary": self._cluster_summary(),
            },
        }

    def seed(self, examples: list[dict[str, Any]]) -> None:
        for item in examples:
            self.store_memory(
                content=item["content"],
                context_tags=item.get("context_tags", []),
                related_to=item.get("related_to", []),
            )

    def _update_importance(
        self,
        node: MemoryNode,
        contextual_relevance: float,
        recency_signal: float,
        frequency_signal: float,
    ) -> float:
        updated = (
            0.35 * node.importance
            + 0.30 * min((node.usage_frequency + 1) / 10.0, 1.0)
            + 0.20 * recency_signal
            + 0.15 * contextual_relevance
        )
        return float(np.clip(updated, 0.0, 1.0))

    def _semantic_search(self, query_vec: np.ndarray, top_k: int) -> tuple[list[str], list[float]]:
        if not self._node_order:
            return [], []

        if USE_FAISS and faiss is not None and self._index is not None:
            query = np.expand_dims(query_vec.astype(np.float32), axis=0)
            distances, indices = self._index.search(query, min(top_k, len(self._node_order)))
            valid = [(self._node_order[i], float(distances[0][j])) for j, i in enumerate(indices[0]) if i != -1]
            return [x[0] for x in valid], [x[1] for x in valid]

        matrix = np.array([self.nodes[node_id].embedding for node_id in self._node_order], dtype=np.float32)
        sims = cosine_similarity(matrix, query_vec)
        ranked_idx = np.argsort(-sims)[:top_k]
        return [self._node_order[i] for i in ranked_idx], [float(sims[i]) for i in ranked_idx]

    def _rebuild_index(self) -> None:
        self._node_order = list(self.nodes.keys())
        if not self._node_order:
            self._index = None
            return

        vectors = np.array([self.nodes[node_id].embedding for node_id in self._node_order], dtype=np.float32)
        norms = np.linalg.norm(vectors, axis=1, keepdims=True)
        vectors = vectors / np.clip(norms, 1e-8, None)

        if USE_FAISS and faiss is not None:
            index = faiss.IndexFlatIP(vectors.shape[1])
            index.add(vectors)
            self._index = index
        else:
            self._index = None

    def _assign_clusters(self) -> None:
        if not self.nodes:
            return

        matrix = np.array([node.embedding for node in self.nodes.values()], dtype=np.float32)
        ids = list(self.nodes.keys())
        clusters = self._simple_threshold_clustering(matrix, threshold=0.62)

        for cluster_id, member_indexes in enumerate(clusters):
            for idx in member_indexes:
                self.nodes[ids[idx]].cluster_id = cluster_id

    def _simple_threshold_clustering(self, matrix: np.ndarray, threshold: float) -> list[list[int]]:
        sims = np.dot(matrix, matrix.T)
        visited = set()
        clusters: list[list[int]] = []

        for i in range(matrix.shape[0]):
            if i in visited:
                continue
            group = [i]
            visited.add(i)
            for j in range(i + 1, matrix.shape[0]):
                if j not in visited and sims[i, j] >= threshold:
                    group.append(j)
                    visited.add(j)
            clusters.append(group)
        return clusters

    def _cluster_summary(self) -> list[dict[str, Any]]:
        grouped: dict[int, list[MemoryNode]] = defaultdict(list)
        for node in self.nodes.values():
            grouped[node.cluster_id or 0].append(node)

        payload = []
        for cluster_id, nodes in grouped.items():
            payload.append(
                {
                    "cluster_id": cluster_id,
                    "size": len(nodes),
                    "avg_importance": round(float(np.mean([n.importance for n in nodes])), 4),
                }
            )
        return sorted(payload, key=lambda c: c["size"], reverse=True)