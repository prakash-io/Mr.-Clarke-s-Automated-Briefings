# Mr. Clarke's Automated Briefing Generator

An AI-powered system that ingests PDF/text documents and automatically generates animated PowerPoint presentations using **100% local AI models** — no API keys, no paid services.

## Architecture

```
PDFs / Text Files
       ↓
  PyMuPDF (Document Ingestion)
       ↓
  LangChain RecursiveCharacterTextSplitter (Chunking)
       ↓
  SentenceTransformers all-MiniLM-L6-v2 (Embeddings)
       ↓
  ChromaDB (Vector Store)
       ↓
  Llama 3 via Ollama (Slide Outline Generation)
       ↓
  python-pptx (PPTX Slide Builder + Animations)
       ↓
  Streamlit (Web UI + Download)
```

## Prerequisites

- **Python 3.10+**
- **Ollama** installed and running with the `llama3` model pulled:
  ```bash
  ollama pull llama3
  ```

## Quick Start

```bash
# 1. Create and activate virtual environment
python3 -m venv venv
source venv/bin/activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. (Optional) Copy and edit environment config
cp .env.example .env

# 4. Start the application
streamlit run src/ui/app.py
```

## Features

- **PDF & Text Ingestion** — PyMuPDF with pdfplumber fallback
- **Smart Chunking** — RecursiveCharacterTextSplitter with metadata preservation
- **Semantic Search** — ChromaDB vector store + HuggingFace embeddings
- **Hybrid Retrieval** — Combines vector similarity + BM25 keyword search
- **Local LLM** — Llama 3 running through Ollama (no API keys needed)
- **Structured Output** — JSON-enforced slide outlines via Pydantic schemas
- **Animated PPTX** — Fade-in animations and slide transitions
- **Citation Tracking** — Automatic references slide with source documents
- **Web Interface** — Streamlit UI for upload, generate, and download

## Project Structure

```
src/
├── config/settings.py          # Configuration and environment
├── document_processing/        # PDF/text ingestion
├── chunking/                   # Text splitting
├── embeddings/                 # HuggingFace embedding factory
├── vector_store/               # ChromaDB wrapper
├── retrieval/                  # Hybrid retriever (vector + BM25)
├── llm/                        # Ollama LLM chain and prompts
├── slide_generator/            # PPTX builder
├── animations/                 # XML animation injection
├── citations/                  # Source tracking
├── visual_assets/              # Image generation (placeholder)
└── ui/                         # Streamlit application
```

## Docker

```bash
docker build -t mr-clarke-briefing .
docker run -p 8501:8501 mr-clarke-briefing
```

> **Note:** Docker deployment requires Ollama to be accessible from within the container.

## Performance Notes

- First run downloads the `all-MiniLM-L6-v2` embedding model (~80MB)
- Llama 3 inference speed depends on your hardware (CPU/GPU)
- ChromaDB persists data locally in `data/vector_db/`
