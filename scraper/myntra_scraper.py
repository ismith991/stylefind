"""
Myntra Fashion Scraper for StyleFind
Scrapes product data from Myntra for catalog expansion.
"""

import requests
from bs4 import BeautifulSoup
import json
import time
import re
import os

HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
    'Accept-Language': 'en-US,en;q=0.5',
}

BASE_URL = "https://www.myntra.com"

# Categories to scrape
CATEGORIES = {
    'saree': '/saree',
    'kurti': '/kurtis',
    'lehenga': '/lehenga-choli',
    'salwar_suit': '/salwar-suits',
    'gown': '/gowns',
    'dupatta': '/dupatta',
}

def scrape_category(category_name, category_url, max_products=30):
    """Scrape products from a Myntra category."""
    print(f"\n{'='*60}")
    print(f"Scraping: {category_name} ({category_url})")
    print('='*60)
    
    products = []
    page = 1
    
    while len(products) < max_products:
        # Try to get the page
        url = f"{BASE_URL}{category_url}?p={page}" if page > 1 else f"{BASE_URL}{category_url}"
        
        print(f"  Fetching page {page}...")
        
        try:
            response = requests.get(url, headers=HEADERS, timeout=15)
            
            if response.status_code != 200:
                print(f"  Failed to fetch: {response.status_code}")
                break
            
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # Find product cards - Myntra uses various selectors
            product_cards = soup.find_all('li', class_='product-base')
            
            if not product_cards:
                # Try alternative selectors
                product_cards = soup.find_all('div', class_='product-product')
            
            if not product_cards:
                product_cards = soup.find_all('a', class_='product-base')
            
            if not product_cards:
                print(f"  No products found on page {page}")
                break
            
            print(f"  Found {len(product_cards)} product cards")
            
            for card in product_cards:
                if len(products) >= max_products:
                    break
                
                try:
                    # Try multiple selectors for product data
                    product_data = extract_product_data(card, category_name)
                    
                    if product_data:
                        products.append(product_data)
                        print(f"    ✓ {product_data['name'][:50]}... - ₹{product_data['price_inr']}")
                        
                except Exception as e:
                    continue
            
            page += 1
            time.sleep(1)  # Respect rate limiting
            
        except Exception as e:
            print(f"  Error: {e}")
            break
    
    print(f"  Total scraped: {len(products)}")
    return products


def extract_product_data(card, category):
    """Extract product data from a card element."""
    
    # Try to find product name
    name = None
    for selector in ['h4', 'h3', '.product-product', '.product-base']:
        name_elem = card.find(selector)
        if name_elem:
            name = name_elem.get_text(strip=True)
            break
    
    # Try href for name
    if not name:
        link = card.find('a')
        if link:
            name = link.get('title') or link.get_text(strip=True)
    
    if not name or len(name) < 5:
        return None
    
    # Find price
    price = 0
    price_elem = card.find('span', class_='product-discountedPrice')
    if not price_elem:
        price_elem = card.find('span', class_='product-price')
    
    if price_elem:
        price_text = price_elem.get_text(strip=True)
        price_match = re.search(r'([\d,]+)', price_text.replace(',', ''))
        if price_match:
            price = int(price_match.group(1))
    
    if price == 0:
        # Default price based on category
        price_defaults = {
            'saree': 2500,
            'kurti': 1500,
            'lehenga': 8000,
            'salwar_suit': 3000,
            'gown': 4000,
            'dupatta': 1000,
        }
        price = price_defaults.get(category, 2000)
    
    # Find image
    image_url = ""
    img = card.find('img')
    if img:
        image_url = img.get('src') or img.get('data-src') or ""
    
    # Find product URL
    product_url = ""
    link = card.find('a')
    if link:
        href = link.get('href', '')
        if href:
            product_url = BASE_URL + href if not href.startswith('http') else href
    
    # Extract brand from name (first word usually)
    brand = name.split()[0] if name else "Unknown"
    
    # Determine occasion and fabric from name
    occasion = categorize_by_occasion(name)
    fabric = categorize_by_fabric(name)
    color = extract_color(name)
    
    return {
        'id': 0,  # Will be numbered later
        'name': name[:100],  # Limit length
        'category': category,
        'color': color,
        'fabric': fabric,
        'occasion': occasion,
        'price_inr': price,
        'description': f"{name} - {fabric} fabric, {color} color, perfect for {occasion}.",
        'myntra_search_url': product_url,
        'image_url': image_url,
    }


def categorize_by_occasion(text):
    """Categorize product by occasion based on keywords."""
    text_lower = text.lower()
    
    if any(w in text_lower for w in ['wedding', 'bridal', 'bride', 'groom', 'marriage']):
        return 'wedding'
    elif any(w in text_lower for w in ['party', 'cocktail', 'evening', 'night']):
        return 'party'
    elif any(w in text_lower for w in ['festival', 'diwali', 'holi', 'durga puja', ' Eid']):
        return 'festival'
    elif any(w in text_lower for w in ['office', 'formal', 'corporate', 'professional']):
        return 'office'
    else:
        return 'casual'


def categorize_by_fabric(text):
    """Categorize product by fabric based on keywords."""
    text_lower = text.lower()
    
    fabrics = ['silk', 'cotton', 'georgette', 'chiffon', 'velvet', 'linen', 'crepe', 
               'banarasi', 'kanjivaram', 'chanderi', 'organza', 'net', 'rayon']
    
    for fabric in fabrics:
        if fabric in text_lower:
            return fabric
    
    return 'cotton'


def extract_color(text):
    """Extract color from product name."""
    colors = ['red', 'blue', 'green', 'pink', 'yellow', 'orange', 'purple', 'maroon',
              'black', 'white', 'navy', 'beige', 'gold', 'silver', 'peach', 'lavender',
              'emerald', 'magenta', 'rust', 'coral', 'teal', 'champagne', 'mint']
    
    text_lower = text.lower()
    
    for color in colors:
        if color in text_lower:
            return color
    
    return 'multi-color'


def generate_descriptions(products):
    """Generate richer descriptions for products."""
    for product in products:
        desc = f"{product['name']}. "
        desc += f"Beautiful {product['color']} {product['fabric']} {product['category']} "
        desc += f"perfect for {product['occasion']} occasions. "
        desc += f"Elegant design with premium quality fabric."
        product['description'] = desc


def main():
    """Main scraping function."""
    print("Starting Myntra Fashion Scraper for StyleFind")
    print("="*60)
    
    all_products = []
    product_id = 1
    
    for category_name, category_url in CATEGORIES.items():
        products = scrape_category(category_name, category_url, max_products=40)
        
        for product in products:
            product['id'] = product_id
            all_products.append(product)
            product_id += 1
    
    # Generate richer descriptions
    generate_descriptions(all_products)
    
    # Save to JSON
    output_file = os.path.join(os.path.dirname(__file__), '..', 'data', 'myntra_products.json')
    os.makedirs(os.path.dirname(output_file), exist_ok=True)
    
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(all_products, f, indent=2, ensure_ascii=False)
    
    print(f"\n{'='*60}")
    print(f"SCRAPING COMPLETE!")
    print(f"Total products: {len(all_products)}")
    print(f"Saved to: {output_file}")
    print('='*60)
    
    # Print category breakdown
    categories_count = {}
    for p in all_products:
        cat = p['category']
        categories_count[cat] = categories_count.get(cat, 0) + 1
    
    print("\nCategory breakdown:")
    for cat, count in categories_count.items():
        print(f"  {cat}: {count}")


if __name__ == "__main__":
    main()
