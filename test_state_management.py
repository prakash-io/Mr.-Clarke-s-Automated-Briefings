import os
import logging
from langchain_core.documents import Document
from src.vector_store.chroma_store import ChromaVectorStore
from src.retrieval.retriever import HybridRetriever

# Configure logging
logging.basicConfig(level=logging.INFO)

def test_document_lifecycle():
    v_store = ChromaVectorStore()
    retriever = HybridRetriever()

    # 1. Add Mock Documents
    doc1_source = "test_doc_A.pdf"
    doc2_source = "test_doc_B.pdf"
    
    docs = [
        Document(page_content="Quantum Computing uses qubits to perform complex calculations.", metadata={"source": doc1_source}),
        Document(page_content="Climate Change is driven by greenhouse gas emissions.", metadata={"source": doc2_source})
    ]
    
    print("\n--- Phase 1: Adding Documents ---")
    v_store.add_documents(docs)

    # 2. Verify both are retrievable
    res_all = retriever.get_relevant_documents("quantum climate", active_sources=[doc1_source, doc2_source])
    print(f"Retrieved {len(res_all)} chunks with all sources active.")
    for r in res_all:
        print(f" - [{r.metadata['source']}] {r.page_content}")

    # 3. Filter by only one doc
    print("\n--- Phase 2: Filtering by Doc A only ---")
    res_filtered = retriever.get_relevant_documents("climate change", active_sources=[doc1_source])
    sources_filtered = [d.metadata['source'] for d in res_filtered]
    if doc2_source not in sources_filtered:
        print("✅ SUCCESS: Filtering worked. Doc B chunks were blocked.")
    else:
        print("❌ FAILED: Filter did not block Doc B.")

    # 4. Delete Doc A
    print("\n--- Phase 3: Deleting Doc A ---")
    v_store.delete_document_by_source(doc1_source)
    
    # 5. Verify Doc A is gone from DB
    res_rem = retriever.get_relevant_documents("quantum", active_sources=[doc1_source, doc2_source])
    sources_rem = [d.metadata['source'] for d in res_rem]
    if doc1_source not in sources_rem:
        print("✅ SUCCESS: Doc A was physically removed from Vector DB.")
    else:
        print("❌ FAILED: Doc A still exists in DB after deletion.")

if __name__ == "__main__":
    test_document_lifecycle()
