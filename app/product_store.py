import pandas as pd
import numpy as np
import faiss
from sentence_transformers import SentenceTransformer
from app.config import PRODUCT_CSV_PATH, EMBEDDING_MODEL, TOP_K_PRODUCTS


class ProductStore:
    def __init__(self):
        self.df = pd.read_csv(PRODUCT_CSV_PATH)
        self.model = SentenceTransformer(EMBEDDING_MODEL)
        self.index = None
        self.embeddings = None
        self._build_index()

    def _build_index(self):
        """Build FAISS index from product descriptions."""
        texts = self.df.apply(self._product_to_text, axis=1).tolist()
        self.embeddings = self.model.encode(texts, normalize_embeddings=True)
        dimension = self.embeddings.shape[1]
        self.index = faiss.IndexFlatIP(dimension)
        self.index.add(np.array(self.embeddings).astype("float32"))

    def _product_to_text(self, row) -> str:
        """Convert a product row to searchable text."""
        return (
            f"{row['name']} by {row['brand']}. "
            f"Category: {row['category']}, {row['subcategory']}. "
            f"For {row['skin_type']} skin. "
            f"Concerns: {row['concern']}. "
            f"Price: Rs {row['price']}. "
            f"{row['description']} "
            f"Key ingredients: {row['ingredients_key']}."
        )

    def search(self, query: str, top_k: int = TOP_K_PRODUCTS) -> list[dict]:
        """Semantic search over products. Returns ranked results with scores."""
        query_embedding = self.model.encode([query], normalize_embeddings=True)
        scores, indices = self.index.search(
            np.array(query_embedding).astype("float32"), top_k
        )
        results = []
        for score, idx in zip(scores[0], indices[0]):
            if idx == -1:
                continue
            product = self.df.iloc[idx].to_dict()
            product["relevance_score"] = round(float(score), 4)
            results.append(product)
        return results

    def get_all_products(self) -> list[dict]:
        """Return all products as list of dicts."""
        return self.df.to_dict(orient="records")

    def get_product_by_id(self, product_id: int) -> dict | None:
        """Get a single product by ID."""
        match = self.df[self.df["id"] == product_id]
        if match.empty:
            return None
        return match.iloc[0].to_dict()


# Singleton instance
product_store = ProductStore()
