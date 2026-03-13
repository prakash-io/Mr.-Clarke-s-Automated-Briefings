import streamlit as st
import os
import time
import logging
import shutil
from pathlib import Path

# Adjust path to allow imports if running directly
import sys
sys.path.append(str(Path(__file__).resolve().parent.parent.parent))

from src.document_processing.ingestion import DocumentIngestor
from src.chunking.splitter import DocumentChunker
from src.vector_store.chroma_store import ChromaVectorStore
from src.retrieval.retriever import HybridRetriever
from src.llm.slide_outline_chain import SlideOutlineGenerator
from src.slide_generator.pptx_builder import PPTXBuilder
from src.citations.tracker import CitationTracker
from src.config.settings import RAW_DATA_DIR, PROCESSED_DATA_DIR

logger = logging.getLogger(__name__)

st.set_page_config(page_title="Mr. Clarke's Automated Briefings", layout="wide", page_icon="📊")

APP_VERSION = "1.4" # Increment this to force session re-init

def init_components():
    """Initializes heavy components once and stores in session state."""
    # Check if we need to force a re-init due to code changes
    if 'app_version' not in st.session_state or st.session_state.app_version != APP_VERSION:
        # HARD PURGE: Clear everything to be safe
        st.session_state.clear()
        st.session_state.app_version = APP_VERSION
        st.rerun()

    if 'initialized' not in st.session_state:
        with st.spinner("Initializing AI components (first load may download models)..."):
            st.session_state.vector_store = ChromaVectorStore()
            st.session_state.retriever = HybridRetriever()
            st.session_state.llm_generator = SlideOutlineGenerator()
            # Track active filenames
            st.session_state.active_docs = []
            st.session_state.initialized = True

def handle_file_upload():
    """Handles the uploading of new documents."""
    uploaded_files = st.file_uploader("Upload Source Documents (PDF, TXT)", accept_multiple_files=True, type=["pdf", "txt"])
    if uploaded_files:
        new_docs_to_process = []
        for file in uploaded_files:
            if file.name not in st.session_state.active_docs:
                path = RAW_DATA_DIR / file.name
                with open(path, "wb") as f:
                    f.write(file.getbuffer())
                st.session_state.active_docs.append(file.name)
                new_docs_to_process.append(path)
        
        if new_docs_to_process:
            with st.spinner(f"Indexing {len(new_docs_to_process)} new documents..."):
                ingestor = DocumentIngestor()
                chunker = DocumentChunker()
                
                # Ingest only the new files
                all_new_chunks = []
                for doc_path in new_docs_to_process:
                    text = ingestor.clean_text(ingestor.extract_text(doc_path))
                    if text.strip():
                        from langchain_core.documents import Document
                        doc_obj = Document(
                            page_content=text,
                            metadata={"source": str(doc_path), "filename": doc_path.name}
                        )
                        chunks = chunker.chunk_langchain_documents([doc_obj])
                        all_new_chunks.extend(chunks)
                
                if all_new_chunks:
                    logger.info(f"Adding {len(all_new_chunks)} chunks to Vector DB.")
                    st.session_state.vector_store.add_documents(all_new_chunks)
                    # Reset retriever to ensure clean state
                    st.session_state.retriever.reset(hard=False)
                    st.success(f"✅ Successfully indexed {len(new_docs_to_process)} documents.")
                    st.rerun()

def delete_document(filename):
    """Deletes a document from the session, filesystem, and vector database."""
    path = RAW_DATA_DIR / filename
    # 1. Update session state
    st.session_state.active_docs.remove(filename)
    # 2. Delete from Vector DB
    st.session_state.vector_store.delete_document_by_source(str(path))
    # 3. Delete from filesystem
    if path.exists():
        os.remove(path)
    # 4. Reset retriever (Hard reset to ensure deletion is permanent)
    st.session_state.retriever.reset(hard=True)
    logger.info(f"Document {filename} deleted and vector store purged.")
    st.success(f"🗑️ Deleted {filename}")
    st.rerun()

def generate_briefing(query: str):
    """Main pipeline execution invoked by UI."""
    st.info("🔍 Retrieving relevant document chunks...")
    
    # Filter only by active documents
    active_paths = [str(RAW_DATA_DIR / f) for f in st.session_state.active_docs]
    retrieved_docs = st.session_state.retriever.get_relevant_documents(query, active_sources=active_paths)

    if not retrieved_docs:
        st.warning("No relevant documents found. The AI will use general knowledge.")
        context = ""
    else:
        context = "\n\n".join([doc.page_content for doc in retrieved_docs])

    model_name = "Gemini 2.0" if os.environ.get("GEMINI_API_KEY") else "Llama 3"
    st.info(f"🤖 {model_name} is designing your presentation...")
    outline = st.session_state.llm_generator.generate_outline(query, context)

    # Handle Citations
    tracker = CitationTracker()
    tracker.add_citations_for_slide(0, retrieved_docs)

    logger.info("Starting PowerPoint assembly...")
    st.info("📊 Assembling PowerPoint file...")
    builder = PPTXBuilder()
    output_filename = f"Briefing_{int(time.time())}.pptx"

    final_path = builder.build_presentation(outline, tracker.get_global_references(), output_filename)
    logger.info(f"Presentation generated at: {final_path}")
    return final_path, outline

# --- UI LAYOUT ---
init_components()

st.title("👨🏻‍🏫 Mr. Clarke's Automated Briefings")
st.markdown("Your **Gemini 2.0 Powered** Presentation Designer. Upload PDFs and let Mr. Clarke build your slides.")

with st.sidebar:
    st.header("📂 Document Manager")
    handle_file_upload()
    
    if st.session_state.active_docs:
        st.subheader("Currently Loaded")
        for doc in st.session_state.active_docs:
            col1, col2 = st.columns([0.8, 0.2])
            col1.caption(f"📄 {doc}")
            if col2.button("🗑️", key=f"del_{doc}"):
                delete_document(doc)
    else:
        st.info("No documents uploaded yet.")

    st.divider()
    st.header("🔑 AI Configuration")
    
    # Check if key already exists in environment (silently)
    env_api_key = os.environ.get("GEMINI_API_KEY")
    
    with st.expander("Configure API Key"):
        new_key = st.text_input("Gemini API Key", value=env_api_key if env_api_key else "", type="password")
        if st.button("Update Key"):
            os.environ["GEMINI_API_KEY"] = new_key
            st.success("Key updated.")
            st.rerun()

    st.divider()
    if st.button("🔄 Reset AI Pipeline", help="Clears session state if you encounter errors after updates."):
        st.session_state.clear()
        st.rerun()

st.divider()

# Generation Form
query = st.text_input("Presentation Topic / Specific Prompt", placeholder="e.g. 10 slides about futuristic AI in healthcare with nature backgrounds")
if st.button("🚀 Generate Presentation", type="primary"):
    if not query:
        st.error("Please enter a presentation topic.")
    elif not st.session_state.active_docs:
        st.warning("No documents loaded. Please upload PDFs to provide context for your briefing.")
    else:
        with st.status("Building Presentation...", expanded=True) as status:
            try:
                final_ppt_path, outline = generate_briefing(query)
                status.update(label="✅ Presentation complete!", state="complete", expanded=False)
                st.balloons()

                # Show outline summary
                st.subheader(f"📑 {outline.presentation_title}")
                st.caption(f"Generated {len(outline.slides)} slides with custom layouts and backgrounds.")

                # Download Button
                with open(final_ppt_path, "rb") as file:
                    st.download_button(
                        label="⬇️ Download .PPTX",
                        data=file,
                        file_name=Path(final_ppt_path).name,
                        mime="application/vnd.openxmlformats-officedocument.presentationml.presentation"
                    )
            except Exception as e:
                status.update(label="❌ Failed to generate presentation.", state="error")
                st.error(str(e))
                logger.exception("Pipeline error")
