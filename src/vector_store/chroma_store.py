import os
from typing import List
from langchain_community.vectorstores import Chroma
from langchain_core.documents import Document
from src.config.settings import VECTOR_DB_DIR, CHROMA_COLLECTION_NAME
from src.embeddings.embedder import EmbedderFactory

class ChromaVectorStore:
    def __init__(self):
        # Ensure path is absolute and resolved to a string for ChromaDB
        self.persist_directory = str(VECTOR_DB_DIR.resolve())
        self.collection_name = CHROMA_COLLECTION_NAME
        self.embedding_function = EmbedderFactory.get_embeddings()
        
        # Initialize or load existing local ChromaDB instance
        self.vector_store = Chroma(
            collection_name=self.collection_name,
            embedding_function=self.embedding_function,
            persist_directory=self.persist_directory
        )

    def add_documents(self, documents: List[Document], batch_size: int = 100):
        """
        Adds documents to Chroma DB in batches to optimize memory and performance.
        Persists automatically in modern ChromaDB versions.
        """
        if not documents:
            return

        total_docs = len(documents)
        print(f"Indexing {total_docs} chunks into Vector DB...")
        
        for i in range(0, len(documents), batch_size):
            batch = documents[i:i + batch_size]
            self.vector_store.add_documents(batch)
            print(f"Processed batch {i // batch_size + 1}/{(total_docs + batch_size - 1) // batch_size}")
            
    def get_retriever(self, search_type="similarity", search_kwargs=None):
        """
        Returns a LangChain retriever configured to query this vector store.
        """
        if search_kwargs is None:
            search_kwargs = {"k": 5} # Retrieve top 5 matching chunks by default
            
        return self.vector_store.as_retriever(
            search_type=search_type,
            search_kwargs=search_kwargs
        )
    
    def delete_document_by_source(self, source_path: str):
        """
        Deletes all chunks associated with a specific source file path.
        """
        print(f"Deleting embeddings for source: {source_path}")
        self.vector_store.delete(where={"source": str(source_path)})
        
    def clear_database(self):
        """Warning: Wipes the entire vector database collections and re-initializes."""
        try:
            print(f"Purging all data from collection: {self.collection_name}")
            self.vector_store.delete_collection()
            # Re-initialize to ensure a fresh start
            self.vector_store = Chroma(
                collection_name=self.collection_name,
                embedding_function=self.embedding_function,
                persist_directory=self.persist_directory
            )
            print("Vector database successfully purged.")
        except Exception as e:
            print(f"Error during database purge: {e}")
            # Fallback re-init
            self.vector_store = Chroma(
                collection_name=self.collection_name,
                embedding_function=self.embedding_function,
                persist_directory=self.persist_directory
            )

if __name__ == "__main__":
    store = ChromaVectorStore()
    print("ChromaDB vector store module ready.")
