from typing import List, Optional
from langchain_core.documents import Document
from langchain_core.retrievers import BaseRetriever
from langchain_community.retrievers import BM25Retriever


class HybridRetriever(BaseRetriever):
    """Hybrid retriever combining vector and keyword search"""
    
    def __init__(
        self,
        vectorstore,
        keyword_retriever: Optional[BM25Retriever] = None,
        vector_weight: float = 0.7
    ):
        self.vectorstore = vectorstore
        self.keyword_retriever = keyword_retriever
        self.vector_weight = vector_weight
    
    async def aget_relevant_documents(
        self,
        query: str,
        k: int = 5
    ) -> List[Document]:
        """Get relevant documents using hybrid approach"""
        # Vector search
        vector_docs = await self.vectorstore.asimilarity_search(query, k=k)
        
        # Keyword search if available
        if self.keyword_retriever:
            keyword_docs = await self.keyword_retriever.aget_relevant_documents(query)
            
            # Merge and rerank
            return self._merge_results(vector_docs, keyword_docs, k)
        
        return vector_docs
    
    def _merge_results(
        self,
        vector_docs: List[Document],
        keyword_docs: List[Document],
        k: int
    ) -> List[Document]:
        """Merge and rerank results from both retrievers"""
        # Simple reciprocal rank fusion
        doc_scores = {}
        
        for rank, doc in enumerate(vector_docs):
            doc_id = doc.metadata.get("id", hash(doc.page_content))
            score = self.vector_weight * (1.0 / (rank + 1))
            doc_scores[doc_id] = (doc, score)
        
        for rank, doc in enumerate(keyword_docs):
            doc_id = doc.metadata.get("id", hash(doc.page_content))
            score = (1 - self.vector_weight) * (1.0 / (rank + 1))
            if doc_id in doc_scores:
                doc_scores[doc_id] = (doc, doc_scores[doc_id][1] + score)
            else:
                doc_scores[doc_id] = (doc, score)
        
        # Sort by score and return top k
        sorted_docs = sorted(doc_scores.values(), key=lambda x: x[1], reverse=True)
        return [doc for doc, _ in sorted_docs[:k]]