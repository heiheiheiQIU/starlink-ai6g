"""Assistant data structures independent from the frozen simulator contracts."""

from dataclasses import dataclass


@dataclass(frozen=True)
class RetrievedChunk:
    chunk_id: int
    collection: str
    title: str
    source_path: str
    content: str
    score: float
