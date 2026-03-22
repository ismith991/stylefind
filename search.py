"""
StyleFind - AI-Powered Fashion Search Engine
Search Module

This module handles similarity search for fashion items.
"""

import json
import os
import numpy as np
from embedder import GeminiEmbedder


class FashionSearch:
    """
    A search engine for fashion items using vector embeddings.
    
    Supports:
    - Text-based semantic search
    - Filtered search by price, category, and occasion
    - Cosine similarity ranking
    """
    
    def __init__(self):
        """Initialize the search engine by loading catalog and embeddings."""
        # Load catalog from JSON file
        catalog_path = os.path.join(os.path.dirname(__file__), "data", "catalog.json")
        
        with open(catalog_path, "r", encoding="utf-8") as f:
            self.catalog = json.load(f)
        
        # Convert embedding lists back to numpy arrays
        for item in self.catalog:
            item['embedding'] = np.array(item['embedding'])
        
        # Initialize embedder
        self.embedder = GeminiEmbedder()
        
        print(f"Loaded {len(self.catalog)} items into search index")
    
    def cosine_similarity(self, vec1: np.ndarray, vec2: np.ndarray) -> float:
        """
        Compute cosine similarity between two numpy vectors.
        
        Args:
            vec1: First numpy array
            vec2: Second numpy array
            
        Returns:
            Float between -1 and 1 representing cosine similarity
        """
        # Compute dot product
        dot_product = np.dot(vec1, vec2)
        
        # Compute magnitudes
        magnitude1 = np.linalg.norm(vec1)
        magnitude2 = np.linalg.norm(vec2)
        
        # Compute cosine similarity
        if magnitude1 == 0 or magnitude2 == 0:
            return 0.0
        
        similarity = dot_product / (magnitude1 * magnitude2)
        
        return float(similarity)
    
    def search(self, query_text: str, top_k: int = 5) -> list:
        """
        Search for fashion items using text query.
        
        Args:
            query_text: The search query text
            top_k: Number of results to return (default: 5)
            
        Returns:
            List of top_k matching items with similarity scores
        """
        # Embed the query
        query_embedding = self.embedder.embed_text(query_text)
        
        # Compute similarity with each item
        results = []
        for item in self.catalog:
            score = self.cosine_similarity(query_embedding, item['embedding'])
            
            # Create result dict with original fields plus score
            result = {
                'id': item['id'],
                'name': item['name'],
                'category': item['category'],
                'color': item['color'],
                'fabric': item['fabric'],
                'occasion': item['occasion'],
                'price_inr': item['price_inr'],
                'description': item['description'],
                'myntra_search_url': item['myntra_search_url'],
                'image_url': item['image_url'],
                'score': round(score, 4),
                'match_percent': round(score * 100, 0)
            }
            results.append(result)
        
        # Sort by score (highest first)
        results.sort(key=lambda x: x['score'], reverse=True)
        
        # Return top_k results
        return results[:top_k]
    
    def search_with_filters(self, query_text: str, 
                          max_price: int = None,
                          category: str = None, 
                          occasion: str = None,
                          top_k: int = 5) -> list:
        """
        Search with optional filters for price, category, and occasion.
        
        Args:
            query_text: The search query text
            max_price: Maximum price in INR (optional)
            category: Filter by category (optional)
            occasion: Filter by occasion (optional)
            top_k: Number of results to return (default: 5)
            
        Returns:
            List of filtered top_k matching items with similarity scores
        """
        # First get ranked search results
        results = self.search(query_text, top_k=len(self.catalog))
        
        # Apply filters
        filtered_results = []
        for item in results:
            # Filter by max price
            if max_price is not None and item['price_inr'] > max_price:
                continue
            
            # Filter by category
            if category is not None and item['category'].lower() != category.lower():
                continue
            
            # Filter by occasion
            if occasion is not None and item['occasion'].lower() != occasion.lower():
                continue
            
            filtered_results.append(item)
        
        # Return top_k filtered results
        return filtered_results[:top_k]


if __name__ == "__main__":
    # Initialize search engine
    search_engine = FashionSearch()
    
    print("\n" + "="*60)
    print("TEST 1: 'something for a summer wedding, light and elegant'")
    print("="*60)
    
    results = search_engine.search("something for a summer wedding, light and elegant", top_k=5)
    for item in results:
        print(f"[{item['match_percent']}%] {item['name']} - {item['category']} - ₹{item['price_inr']}")
    
    print("\n" + "="*60)
    print("TEST 2: 'casual everyday kurti under 1000 rupees'")
    print("="*60)
    
    # Using search_with_filters for price filter
    results = search_engine.search_with_filters(
        "casual everyday kurti under 1000 rupees", 
        max_price=1000,
        top_k=5
    )
    for item in results:
        print(f"[{item['match_percent']}%] {item['name']} - {item['category']} - ₹{item['price_inr']}")
    
    print("\n" + "="*60)
    print("TEST 3: 'party wear gown that makes a statement'")
    print("="*60)
    
    results = search_engine.search("party wear gown that makes a statement", top_k=5)
    for item in results:
        print(f"[{item['match_percent']}%] {item['name']} - {item['category']} - ₹{item['price_inr']}")
    
    print("\n✅ All tests completed!")
