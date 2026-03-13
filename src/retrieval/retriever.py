from typing import List
from langchain_core.documents import Document
from langchain_classic.retrievers.ensemble import EnsembleRetriever
from langchain_community.retrievers import BM25Retriever
from src.vector_store.chroma_store import ChromaVectorStore

class HybridRetriever:
    def __init__(self, k_vector: int = 4, k_bm25: int = 3, vector_weight: float = 0.7):
        """
        Initializes a hybrid retriever combining Vector DB (Semantic) and BM25 (Keyword) search.
        """
        # 1. Setup Vector Retriever
        self.vector_store = ChromaVectorStore()
        self.vector_retriever = self.vector_store.get_retriever(
            search_type="similarity",
            search_kwargs={"k": k_vector}
        )
        
        # 2. Setup BM25 Retriever
        # BM25 requires initializing with the full corpus.
        # In a real app we would load the docs from Chroma or maintain a parallel structure.
        self.k_bm25 = k_bm25
        self.bm25_retriever = None
        self.vector_weight = vector_weight
        self.hybrid_retriever = None

    def initialize_bm25(self, documents: List[Document]):
        """
        Must be called after documents are chunked and ready to be ingested,
        so BM25 can build its keyword index.
        """
        if not documents:
            return
            
        print("Initializing BM25 Keyword Retriever...")
        self.bm25_retriever = BM25Retriever.from_documents(documents)
        self.bm25_retriever.k = self.k_bm25
        
        # 3. Create Ensemble Retriever
        self.hybrid_retriever = EnsembleRetriever(
            retrievers=[self.vector_retriever, self.bm25_retriever],
            weights=[self.vector_weight, 1.0 - self.vector_weight]
        )
        print("Hybrid Retriever Ensemble created.")

    def get_relevant_documents(self, query: str, active_sources: List[str] = None) -> List[Document]:
        """
        Retrieves matching chunks based on the user query.
        If active_sources is provided, filters results to only include those files.
        """
        search_kwargs = {"k": 5}
        if active_sources:
            # Metadata filter for Chroma
            search_kwargs["filter"] = {"source": {"$in": [str(s) for s in active_sources]}}
        
        # We need to update the vector retriever with the filter if it exists
        self.vector_retriever = self.vector_store.get_retriever(
            search_type="similarity",
            search_kwargs=search_kwargs
        )
        
        # If hybrid exists, we re-ensemble with the new filter
        if self.bm25_retriever:
            self.hybrid_retriever = EnsembleRetriever(
                retrievers=[self.vector_retriever, self.bm25_retriever],
                weights=[self.vector_weight, 1.0 - self.vector_weight]
            )

        if self.hybrid_retriever and not active_sources: # BM25 doesn't take 'filter' easily in this setup
            return self.hybrid_retriever.invoke(query)
        else:
            # Fallback to vector search with filter (BM25 filtering is more complex to sync)
            return self.vector_retriever.invoke(query)

    def reset(self, hard: bool = False):
        """
        Completely reset the retriever state. 
        If hard=True, it wipes the underlying vector database too.
        """
        if hasattr(self, "documents"):
            self.documents = []
        
        self.bm25_retriever = None
        self.hybrid_retriever = None
        
        if hard:
            print("Performing HARD reset of Vector DB...")
            self.vector_store.clear_database()
            
        print("Retriever state synchronized and reset.")

if __name__ == "__main__":
    retriever = HybridRetriever()
    print("Hybrid retriever module ready.")
