import os
from langchain_community.embeddings import HuggingFaceEmbeddings
from src.config.settings import LOCAL_EMBEDDING_MODEL

class EmbedderFactory:
    """
    Factory to initialize local HuggingFace Embeddings.
    """

    @staticmethod
    def get_embeddings():
        print(f"Initializing Local HuggingFace Embeddings: {LOCAL_EMBEDDING_MODEL}...")
        # Automatically downloads the Sentence Transformer model if not present
        return HuggingFaceEmbeddings(
            model_name=LOCAL_EMBEDDING_MODEL,
            model_kwargs={'device': 'cpu'}, # Can be set to 'cuda' or 'mps' depending on hardware
            encode_kwargs={'normalize_embeddings': True}
        )

if __name__ == "__main__":
    embeddings = EmbedderFactory.get_embeddings()
    print("Embeddings module ready.")
