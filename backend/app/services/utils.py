from __future__ import annotations

from datetime import datetime

import numpy as np


def cosine_similarity(matrix: np.ndarray, query: np.ndarray) -> np.ndarray:
    if matrix.size == 0:
        return np.array([], dtype=np.float32)

    matrix_norms = np.linalg.norm(matrix, axis=1)
    query_norm = np.linalg.norm(query)

    safe_matrix_norms = np.where(matrix_norms == 0, 1e-8, matrix_norms)
    safe_query_norm = query_norm if query_norm != 0 else 1e-8

    return np.dot(matrix, query) / (safe_matrix_norms * safe_query_norm)


def recency_weight(ts: datetime, now: datetime | None = None) -> float:
    now = now or datetime.utcnow()
    age_hours = max((now - ts).total_seconds() / 3600.0, 0.0)
    return float(np.exp(-0.02 * age_hours))


def jaccard_overlap(a: list[str], b: list[str]) -> float:
    set_a, set_b = set(a), set(b)
    if not set_a and not set_b:
        return 1.0
    if not set_a or not set_b:
        return 0.0
    return len(set_a.intersection(set_b)) / len(set_a.union(set_b))