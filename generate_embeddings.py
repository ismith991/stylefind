import json
import os
import time
from embedder import GeminiEmbedder

def main():
    print("Starting catalog embedding generation...")
    # Load scraped products
    input_file = os.path.join("data", "myntra_products.json")
    if not os.path.exists(input_file):
        print(f"Error: Could not find {input_file}")
        return
        
    with open(input_file, 'r', encoding='utf-8') as f:
        products = json.load(f)
        
    print(f"Loaded {len(products)} products to embed.")
    
    embedder = GeminiEmbedder()
    catalog = []
    
    for i, item in enumerate(products, 1):
        rich_text = f"{item['name']} {item['category']} {item['color']} {item['fabric']} {item['occasion']} {item['description']}"
        print(f"[{i}/{len(products)}] Embedding: {item['name'][:50]}")
        
        success = False
        retries = 3
        while not success and retries > 0:
            try:
                embedding = embedder.embed_text(rich_text)
                
                item_with_embedding = item.copy()
                item_with_embedding['embedding'] = embedding.tolist()
                catalog.append(item_with_embedding)
                success = True
                
            except Exception as e:
                print(f"  Error: {e}")
                retries -= 1
                if retries <= 0:
                    print("  Failed to embed item, skipping.")
                    
    # Save the embedded catalog
    output_file = os.path.join("data", "catalog.json")
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(catalog, f, indent=2, ensure_ascii=False)
        
    print("\n" + "="*50)
    print(f"✅ Embedded Catalog Generated successfully!")
    print(f"Total items embedded: {len(catalog)}")
    print("="*50)

if __name__ == "__main__":
    main()
