"""Turns text into vectors with a small model that runs on this machine."""

import os
from functools import lru_cache

MODEL = "BAAI/bge-small-en-v1.5"
SIZE = 384


@lru_cache(maxsize=1)
def _model():
    from fastembed import TextEmbedding

    return TextEmbedding(MODEL, cache_dir=os.environ.get("MODEL_DIR"))


def embed(texts):
    return [vector.tolist() for vector in _model().embed(list(texts))]
