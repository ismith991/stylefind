import os
import numpy as np
import google.generativeai as genai
from dotenv import load_load, find_dotenv

load_dotenv()

class GeminiEmbedder:
    """Restored Google Gemini Embedding 2 for high-quality semantic internet search."""
    def __init__(self):
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            print("WARNING: GEMINI_API_KEY is not set in the environment.")
        genai.configure(api_key=api_key)
        # Using Google's embedding model 2
        self.model_name = 'models/text-embedding-004'

    def embed_text(self, text: str) -> np.ndarray:
        try:
            result = genai.embed_content(
                model=self.model_name,
                content=text,
                task_type="retrieval_query",
            )
            return np.array(result['embedding'])
        except Exception as e:
            print(f"Gemini API Error: {e}")
            return np.zeros(768)

    def embed_batch(self, texts: list[str]) -> list:
        """Batch embed multiple strings efficiently via Gemini API."""
        if not texts:
            return []
        try:
            # Gemini supports batch embeddings by passing a list
            result = genai.embed_content(
                model=self.model_name,
                content=texts,
                task_type="retrieval_document",
            )
            return [np.array(emb) for emb in result['embedding']]
        except Exception as e:
            print(f"Gemini API Batch Error: {e}")
            return [np.zeros(768) for _ in texts]

