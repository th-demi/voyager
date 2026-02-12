from typing import List, Optional

from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter
from sqlalchemy.ext.asyncio import AsyncSession
from uuid import UUID

from app.core.config import settings
from app.core.logging import get_logger
from app.models.destination import Destination, DestinationGuide
from app.rag.embeddings import get_embeddings
from app.rag.vectorstore import get_vectorstore
from app.services.base import BaseService

logger = get_logger(__name__)


class RAGService(BaseService[Destination]):
    """Retrieval-Augmented Generation service"""
    
    def __init__(self, db: AsyncSession):
        super().__init__(db)
        self.embeddings = get_embeddings()
        self.vectorstore = get_vectorstore()
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=200,
            separators=["\n\n", "\n", ". ", " ", ""]
        )
    
    async def search_destinations(
        self,
        query: str,
        filters: Optional[dict] = None,
        page: int = 1,
        page_size: int = 20
    ) -> List[dict]:
        """Semantic search for destinations"""
        # Build filter
        where_filter = {}
        if filters:
            if filters.get("season"):
                where_filter["season"] = filters["season"]
            if filters.get("budget"):
                where_filter["budget"] = filters["budget"]
        
        # Search
        results = await self.vectorstore.similarity_search(
            query=query,
            k=page_size,
            filter=where_filter
        )
        
        # Format results
        formatted = []
        for doc in results:
            formatted.append({
                "id": doc.metadata.get("destination_id"),
                "content": doc.page_content,
                "metadata": doc.metadata,
                "score": getattr(doc, "score", None)
            })
        
        return formatted
    
    async def ingest_destination_content(
        self,
        destination_id: str,
        content: str,
        metadata: dict
    ) -> int:
        """Ingest content into vector store"""
        # Split content
        chunks = self.text_splitter.split_text(content)
        
        # Create documents
        documents = []
        for i, chunk in enumerate(chunks):
            doc = Document(
                page_content=chunk,
                metadata={
                    **metadata,
                    "destination_id": destination_id,
                    "chunk_index": i,
                    "total_chunks": len(chunks)
                }
            )
            documents.append(doc)
        
        # Add to vector store
        await self.vectorstore.aadd_documents(documents)
        
        # Save to database
        for i, chunk in enumerate(chunks):
            guide = DestinationGuide(
                destination_id=destination_id,
                title=metadata.get("title", f"Guide {i}"),
                content=chunk,
                chunk_index=i,
                total_chunks=len(chunks),
                source=metadata.get("source", "manual"),
                language=metadata.get("language", "en")
            )
            self.db.add(guide)
        
        await self.commit()
        
        return len(chunks)
    
    async def generate_destination_insights(
        self,
        destination_id: str,
        user_preferences: Optional[dict] = None
    ) -> str:
        """Generate personalized insights"""
        # Retrieve relevant documents
        docs = await self.vectorstore.asimilarity_search(
            query="hidden gems local tips culture food safety",
            k=5,
            filter={"destination_id": destination_id}
        )
        
        context = "\n\n".join([d.page_content for d in docs])
        
        # Generate insights using LLM
        from langchain_openai import ChatOpenAI
        
        llm = ChatOpenAI(
            model=settings.CHAT_MODEL,
            temperature=0.7
        )
        
        prompt = f"""Based on the following information about a destination, 
        provide personalized travel insights.
        
        User Preferences: {user_preferences or 'General traveler'}
        
        Destination Information:
        {context}
        
        Provide insights on:
        1. Hidden gems and local favorites
        2. Cultural etiquette and customs
        3. Food and dining recommendations
        4. Safety tips and areas to avoid
        5. Money-saving strategies
        """
        
        response = await llm.ainvoke(prompt)
        return response.content
    
    async def get_destination(self, destination_id: str) -> Optional[dict]:
        """Get destination by ID"""
        result = await self.db.execute(
            select(Destination).where(Destination.id == destination_id)
        )
        dest = result.scalar_one_or_none()
        
        if not dest:
            return None
        
        return {
            "id": str(dest.id),
            "name": dest.name,
            "country": dest.country,
            "description": dest.description,
            "tags": dest.tags,
            "best_time_to_visit": dest.best_time_to_visit
        }
    
    async def get_activities_for_destination(
        self,
        destination_id: Optional[UUID]
    ) -> List:
        """Get activities for destination"""
        if not destination_id:
            return []
        
        from app.models.trip import Activity
        result = await self.db.execute(
            select(Activity).where(Activity.destination_id == destination_id)
        )
        return result.scalars().all()
    
    async def autocomplete(self, query: str, limit: int = 10) -> List[dict]:
        """Autocomplete destination names"""
        result = await self.db.execute(
            select(Destination)
            .where(Destination.name.ilike(f"%{query}%"))
            .limit(limit)
        )
        destinations = result.scalars().all()
        
        return [
            {
                "id": str(d.id),
                "name": d.name,
                "country": d.country,
                "type": "destination"
            }
            for d in destinations
        ]
    
    async def get_activities(
        self,
        destination_id: str,
        filters: dict,
        page: int,
        page_size: int
    ) -> List[dict]:
        """Get activities with filtering"""
        from app.models.trip import Activity
        
        query = select(Activity).where(Activity.destination_id == destination_id)
        
        if filters.get("category"):
            query = query.where(Activity.activity_type == filters["category"])
        
        if filters.get("price_level"):
            query = query.where(Activity.price_level <= filters["price_level"])
        
        query = query.offset((page - 1) * page_size).limit(page_size)
        
        result = await self.db.execute(query)
        activities = result.scalars().all()
        
        return [
            {
                "id": str(a.id),
                "name": a.name,
                "type": a.activity_type.value,
                "cost": a.cost_estimate,
                "rating": a.avg_rating
            }
            for a in activities
        ]


# Singleton for non-DB operations
_rag_service_instance = None

def get_rag_service():
    global _rag_service_instance
    if _rag_service_instance is None:
        from app.core.database import AsyncSessionLocal
        # Note: This is for sync contexts, prefer dependency injection
        _rag_service_instance = RAGService(None)
    return _rag_service_instance