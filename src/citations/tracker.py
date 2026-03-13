from typing import List, Dict
from pathlib import Path
from langchain_core.documents import Document


class CitationTracker:
    """
    Tracks which documents and chunks were used to answer specific queries or generate slides.
    """
    def __init__(self):
        # Maps slide indices (or IDs) to a list of source references
        self.slide_citations: Dict[int, List[dict]] = {}
        # A global set of all unique references used in the entire presentation
        self.global_references: List[dict] = []

    def add_citations_for_slide(self, slide_index: int, documents: List[Document]):
        """
        Extracts metadata from used documents and stores it.
        """
        citations = []
        for doc in documents:
            source = doc.metadata.get("source", "Unknown Source")
            page = doc.metadata.get("page", "N/A")

            ref = {"source": source, "page": page}
            if ref not in citations:
                citations.append(ref)

            if ref not in self.global_references:
                self.global_references.append(ref)

        self.slide_citations[slide_index] = citations

    def get_citations_for_slide(self, slide_index: int) -> List[dict]:
        return self.slide_citations.get(slide_index, [])

    def get_global_references(self) -> List[str]:
        """
        Formats the global references into a printable list of strings for the 'References' slide.
        """
        formatted = []
        for i, ref in enumerate(self.global_references):
            formatted.append(f"[{i+1}] {Path(ref['source']).name} (Page: {ref['page']})")
        return formatted


if __name__ == "__main__":
    tracker = CitationTracker()
    print("Citation tracker module ready.")
