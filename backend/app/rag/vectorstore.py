from functools import lru_cache

from langchain_community.vectorstores import PGVector

from app.core.config import settings


@lru_cache()
def get_vectorstore():
    """Get cached vectorstore instance"""
    return PGVector(
        connection_string=settings.DATABASE_URL.replace("+asyncpg", ""),
        embedding_function=get_embeddings(),
        collection_name="destination_knowledge",
        use_jsonb=True
    )