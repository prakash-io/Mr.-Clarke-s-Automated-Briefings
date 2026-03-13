import os
from pathlib import Path
from typing import List
import fitz  # PyMuPDF
import pdfplumber
import pytesseract
from PIL import Image
from langchain_core.documents import Document

class DocumentIngestor:
    def __init__(self):
        pass

    def extract_text_from_pdf(self, file_path: str | Path) -> str:
        """
        Primary extraction using PyMuPDF (fitz)
        """
        text = ""
        doc = fitz.open(file_path)
        for page in doc:
            text += page.get_text()
        return text

    def extract_text_with_pdfplumber(self, file_path: str | Path) -> str:
        """
        Fallback extraction using pdfplumber if fitz fails or for complex layouts
        """
        text = ""
        with pdfplumber.open(file_path) as pdf:
            for page in pdf.pages:
                extracted = page.extract_text()
                if extracted:
                    text += extracted + "\n"
        return text

    def ocr_extract_from_image(self, image_path: str | Path) -> str:
        """
        OCR extraction using pytesseract for scanned images
        """
        img = Image.open(image_path)
        return pytesseract.image_to_string(img)

    def extract_text(self, file_path: str | Path) -> str:
        """
        Unified method to extract text from a document.
        Attempts PyMuPDF first, then pdfplumber if text is minimal, then OCR if needed.
        """
        path = Path(file_path)
        if path.suffix.lower() == ".pdf":
            try:
                text = self.extract_text_from_pdf(path)
                # If text is very short, it might be a scanned PDF or complex layout
                if len(text.strip()) < 50:
                    text = self.extract_text_with_pdfplumber(path)
                return text
            except Exception as e:
                print(f"Error extracting from PDF {path}: {e}")
                return ""
        elif path.suffix.lower() in [".png", ".jpg", ".jpeg"]:
            return self.ocr_extract_from_image(path)
        elif path.suffix.lower() == ".txt":
            with open(path, "r", encoding="utf-8") as f:
                return f.read()
        else:
            raise ValueError(f"Unsupported file type: {path.suffix}")

    def ingest_directory(self, directory_path: str | Path) -> List[Document]:
        """
        Ingests all supported files in a directory and returns LangChain Documents
        """
        documents = []
        path = Path(directory_path)
        for file_path in path.glob("*"):
            if file_path.suffix.lower() in [".pdf", ".txt", ".png", ".jpg", ".jpeg"]:
                extracted_text = self.clean_text(self.extract_text(file_path))
                if extracted_text.strip():
                     doc = Document(
                         page_content=extracted_text,
                         metadata={"source": str(file_path), "filename": file_path.name}
                     )
                     documents.append(doc)
        return documents
        
    def clean_text(self, text: str) -> str:
        """
        Basic pre-processing and cleaning of extracted text.
        """
        # Remove null characters and excessive whitespace
        text = text.replace("\x00", "")
        text = " ".join(text.split())
        return text

if __name__ == "__main__":
    # Test block
    print("Ingestion module ready.")
