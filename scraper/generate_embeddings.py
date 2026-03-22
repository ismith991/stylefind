"""
Generate embeddings for the expanded catalog using Gemini.
"""

import json
import os
import sys

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from embedder import GeminiEmbedder

def main():
    """Generate embeddings for expanded catalog."""
    
    print("Loading catalog...")
    
    # Load expanded catalog
    catalog_file = os.path.join(os.path.dirname(__file__), '..', 'data', 'catalog_expanded.json')
    with open(catalog_file, 'r', encoding='utf-8') as f:
        catalog = json.load(f)
    
    print(f"Loaded {len(catalog)} products")
    
    # Initialize embedder
    print("\nInitializing Gemini embedder...")
    embedder = GeminiEmbedder()
    
    # Generate embeddings for each product
    print("\nGenerating embeddings...")
    
    for i, product in enumerate(catalog):
        # Create rich text for embedding
        rich_text = f"{product['name']} {product['category']} {product['color']} {product['fabric']} {product['occasion']} {product['description']}"
        
        try:
            embedding = embedder.embed_text(rich_text)
            product['embedding'] = embedding.tolist()
            
            if (i + 1) % 20 == 0:
                print(f"  Processed {i + 1}/{len(catalog)} products...")
                
        except Exception as e:
            print(f"  Error processing product {product['id']}: {e}")
            # Use zeros as fallback
            product['embedding'] = [0.0] * 768
    
    # Save catalog with embeddings
    output_file = os.path.join(os.path.dirname(__file__), '..', 'data', 'catalog.json')
    
    print(f"\nSaving to {output_file}...")
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(catalog, f, indent=2, ensure_ascii=False)
    
    print(f"\n✓ Complete! {len(catalog)} products with embeddings saved to catalog.json")
    
    # Show sample
    print("\nSample product:")
    sample = catalog[0]
    print(f"  Name: {sample['name']}")
    print(f"  Category: {sample['category']}")
    print(f"  Price: ₹{sample['price_inr']}")
    print(f"  Embedding dims: {len(sample['embedding'])}")


if __name__ == "__main__":
    main()
