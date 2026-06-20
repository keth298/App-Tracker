import struct
from typing import List
from sqlmodel import Session, select
from sentence_transformers import SentenceTransformer
from ..models import PastAnswer
from ..config import settings

_model: SentenceTransformer = None


def _get_model() -> SentenceTransformer:
    global _model
    if _model is None:
        _model = SentenceTransformer(settings.embedding_model)
    return _model


def _encode(text: str) -> bytes:
    model = _get_model()
    vec = model.encode(text, normalize_embeddings=True)
    return struct.pack(f"{len(vec)}f", *vec)


def _decode(data: bytes) -> list:
    n = len(data) // 4
    return list(struct.unpack(f"{n}f", data))


def _cosine(a: list, b: list) -> float:
    dot = sum(x * y for x, y in zip(a, b))
    return dot


async def embed_and_store(pa: PastAnswer, session: Session):
    pa.embedding = _encode(pa.question + " " + pa.answer_text)
    session.add(pa)
    session.commit()
    session.refresh(pa)


def find_similar_answers(query: str, session: Session, top_k: int = 3) -> List[PastAnswer]:
    q_vec = _decode(_encode(query))
    all_answers = session.exec(select(PastAnswer).where(PastAnswer.embedding != None)).all()
    if not all_answers:
        return []
    scored = []
    for pa in all_answers:
        vec = _decode(pa.embedding)
        score = _cosine(q_vec, vec)
        scored.append((score, pa))
    scored.sort(key=lambda x: x[0], reverse=True)
    return [pa for _, pa in scored[:top_k]]
