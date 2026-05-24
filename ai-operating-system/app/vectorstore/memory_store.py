from dataclasses import dataclass
from sqlalchemy import select
from app.database.session import AsyncSessionLocal
from app.models.entities import MemoryRecord


@dataclass(frozen=True)
class MemoryHit:
    text: str
    metadata: dict
    score: float


class SimpleMemoryStore:
    """Lightweight fallback memory search. Swap with ChromaDB/FAISS in production."""

    async def add(self, namespace: str, text: str, metadata: dict | None = None) -> int:
        async with AsyncSessionLocal() as db:
            record = MemoryRecord(namespace=namespace, text=text, metadata_json=metadata or {})
            db.add(record)
            await db.commit()
            await db.refresh(record)
            return record.id

    async def search(self, namespace: str, query: str, limit: int = 5) -> list[MemoryHit]:
        query_terms = set(query.lower().split())
        async with AsyncSessionLocal() as db:
            records = (await db.execute(select(MemoryRecord).where(MemoryRecord.namespace == namespace))).scalars().all()
        scored: list[MemoryHit] = []
        for record in records:
            terms = set(record.text.lower().split())
            score = len(query_terms & terms) / max(len(query_terms), 1)
            if score > 0:
                scored.append(MemoryHit(record.text, record.metadata_json, score))
        return sorted(scored, key=lambda hit: hit.score, reverse=True)[:limit]


memory_store = SimpleMemoryStore()
