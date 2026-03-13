from typing import List
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.documents import Document
from src.config.settings import CHUNK_SIZE, CHUNK_OVERLAP


class DocumentChunker:
    def __init__(self, chunk_size: int = CHUNK_SIZE, chunk_overlap: int = CHUNK_OVERLAP):
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap

        # Configure Langchain splitter using character-based splitting
        # This avoids dependency on OpenAI-specific tokenizers
        self.langchain_splitter = RecursiveCharacterTextSplitter(
            chunk_size=self.chunk_size,
            chunk_overlap=self.chunk_overlap,
            separators=["\n\n", "\n", ". ", "! ", "? ", " ", ""],
            length_function=len,
        )

    def chunk_langchain_documents(self, documents: List[Document]) -> List[Document]:
        """
        Splits LangChain documents into smaller chunks.
        Preserves metadata from the original documents.
        """
        return self.langchain_splitter.split_documents(documents)


if __name__ == "__main__":
    print("Chunker module ready.")
