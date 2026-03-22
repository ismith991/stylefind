"""
Myntra API-based Product Fetcher
Uses Myntra's internal API for more reliable data extraction.
"""

import requests
import json
import time
import os
import re

HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Accept': 'application/json',
    'Referer': 'https://www.myntra.com/',
}

BASE_API = "https://www.myntra.com/api/myntra"

# Search suggestions API (works better)
SEARCH_API = "https://www.myntra.com/api/myntra/catalog/search"

def get_products_from_search(query, size=30):
    """Get products using Myntra's search API."""
    print(f"\nSearching: {query}")
    
    params = {
        'q': query,
        'rows': size,
        'p': 1,
        'platform': 'Desktop',
        'sort': 'popular',
    }
    
    try:
        response = requests.get(SEARCH_API, params=params, headers=HEADERS, timeout=15)
        
        if response.status_code == 200:
            data = response.json()
            return data.get('products', [])
        else:
            print(f"  Failed: {response.status_code}")
            return []
    except Exception as e:
        print(f"  Error: {e}")
        return []


def parse_product(product_data, category):
    """Parse API product data into our format."""
    
    try:
        # Extract basics
        name = product_data.get('productName', product_data.get('name', ''))
        if not name:
            return None
        
        # Extract price
        price = product_data.get('price', 0)
        if price == 0:
            # Try other price fields
            price = product_data.get('price', product_data.get('sellingPrice', 0))
        
        # Extract image
        image_url = ""
        images = product_data.get('images', [])
        if images:
            image_url = images[0].get('src', images[0].get('url', ''))
        
        # Extract URL
        product_url = f"https://www.myntra.com/{product_data.get('landingPageUrl', product_data.get('url', ''))}"
        
        # Extract brand
        brand = product_data.get('brandName', product_data.get('brand', 'Unknown'))
        
        # Extract color
        color = product_data.get('color', 'multi-color')
        
        # Determine category from query if not provided
        cat = category
        
        # Determine occasion
        occasion = categorize_by_occasion(name)
        
        # Determine fabric
        fabric = categorize_by_fabric(name)
        
        return {
            'id': 0,
            'name': f"{brand} {name}"[:100],
            'category': cat,
            'color': color,
            'fabric': fabric,
            'occasion': occasion,
            'price_inr': int(price),
            'description': f"{brand} {name}. {fabric.title()} fabric in {color}. Perfect for {occasion}.",
            'myntra_search_url': product_url,
            'image_url': image_url,
        }
        
    except Exception as e:
        return None


def categorize_by_occasion(text):
    """Categorize product by occasion."""
    text_lower = str(text).lower()
    
    keywords_occasion = {
        'wedding': ['wedding', 'bridal', 'bride', 'groom', 'marriage', 'reception', 'sangeet'],
        'party': ['party', 'cocktail', 'evening', 'night', 'function', 'celebration'],
        'festival': ['festival', 'diwali', 'holi', 'eid', 'durga puja', 'navratri'],
        'office': ['office', 'formal', 'corporate', 'professional', 'work'],
    }
    
    for occasion, keywords in keywords_occasion.items():
        if any(k in text_lower for k in keywords):
            return occasion
    
    return 'casual'


def categorize_by_fabric(text):
    """Categorize product by fabric."""
    text_lower = str(text).lower()
    
    fabrics = ['silk', 'cotton', 'georgette', 'chiffon', 'velvet', 'linen', 'crepe', 
               'banarasi', 'kanjivaram', 'chanderi', 'organza', 'net', 'rayon',
               'satin', 'tissue', 'jammer', 'palazzo', 'shantoon']
    
    for fabric in fabrics:
        if fabric in text_lower:
            return fabric
    
    return 'cotton'


def main():
    """Main function to fetch products."""
    print("Myntra API Product Fetcher for StyleFind")
    print("="*60)
    
    # Search queries for each category
    queries = {
        'saree': 'saree',
        'kurti': 'kurti for women',
        'lehenga': 'lehenga choli',
        'salwar_suit': 'salwar suit women',
        'gown': 'gown for women',
        'dupatta': 'dupatta for women',
    }
    
    all_products = []
    product_id = 1
    
    for category, query in queries.items():
        print(f"\n{'='*40}")
        print(f"Category: {category}")
        print('='*40)
        
        products = get_products_from_search(query, size=40)
        
        print(f"Found {len(products)} raw products")
        
        for p in products:
            parsed = parse_product(p, category)
            if parsed:
                parsed['id'] = product_id
                all_products.append(parsed)
                product_id += 1
                print(f"  ✓ {parsed['name'][:50]}... - ₹{parsed['price_inr']}")
        
        time.sleep(0.5)  # Rate limiting
    
    # Save to JSON
    output_file = os.path.join(os.path.dirname(__file__), '..', 'data', 'myntra_api_products.json')
    
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(all_products, f, indent=2, ensure_ascii=False)
    
    print(f"\n{'='*60}")
    print(f"COMPLETE! Total: {len(all_products)}")
    print(f"Saved: {output_file}")
    print('='*60)


if __name__ == "__main__":
    main()
