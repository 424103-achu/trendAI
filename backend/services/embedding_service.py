from sentence_transformers import SentenceTransformer
from utils.logger import get_logger
import numpy as np

logger = get_logger(__name__)

# all-MiniLM-L6-v2: 384-dim, fast, runs on CPU comfortably
# (saves GPU VRAM for Ollama)
_model = None


def get_embedding_model() -> SentenceTransformer:
    global _model
    if _model is None:
        logger.info("Loading sentence-transformer model...")
        _model = SentenceTransformer("all-MiniLM-L6-v2")
    return _model


def embed_text(text: str) -> list[float]:
    model = get_embedding_model()
    embedding = model.encode(text, convert_to_numpy=True)
    return embedding.tolist()


def embed_batch(texts: list[str]) -> list[list[float]]:
    model = get_embedding_model()
    embeddings = model.encode(texts, convert_to_numpy=True, batch_size=32)
    return embeddings.tolist()
