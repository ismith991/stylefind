"""
StyleFind Catalog Generator
Generates realistic fashion products based on proven patterns.
Also adds Nepal-specific items for local market.
"""

import json
import random
import os

# Base product templates
TEMPLATES = {
    'saree': [
        "Silk Saree in {color}",
        "Banarasi Silk Saree {color}",
        "Cotton Print Saree {color}",
        "Chiffon Saree with {color}",
        "Georgette Saree {color}",
        "Organza Saree {color}",
        "Kanjivaram Silk Saree {color}",
        "Chanderi Silk Saree {color}",
        "Bandhani Saree {color}",
        "Tissue Saree {color}",
        "Linen Saree {color}",
        "Soft Silk Saree {color}",
    ],
    'kurti': [
        "Cotton Kurti {color}",
        "Anarkali Kurti {color}",
        "Straight Cut Kurti {color}",
        "A-Line Kurti {color}",
        "Long Kurti with {color}",
        "Party Wear Kurti {color}",
        "Embroidered Kurti {color}",
        "Printed Kurti {color}",
        "Silk Kurti {color}",
        "Rayon Kurti {color}",
    ],
    'lehenga': [
        "Bridal Lehenga {color}",
        "Party Wear Lehenga {color}",
        "Festive Lehenga {color}",
        "Designer Lehenga {color}",
        "Sequin Lehenga {color}",
        "Mirror Work Lehenga {color}",
        "Silk Lehenga {color}",
        "Velvet Lehenga {color}",
        "Reception Lehenga {color}",
        "Mehendi Lehenga {color}",
    ],
    'salwar_suit': [
        "Patiala Suit {color}",
        "Palazzo Suit {color}",
        "Churidar Suit {color}",
        "Cotton Suit {color}",
        "Silk Suit {color}",
        "Pakistani Suit {color}",
        "Georgette Suit {color}",
        "Designer Suit {color}",
    ],
    'gown': [
        "Designer Gown {color}",
        "Party Wear Gown {color}",
        "Evening Gown {color}",
        "Cocktail Gown {color}",
        "Maxi Gown {color}",
        "Ball Gown {color}",
        "Indo-Western Gown {color}",
        "Floral Print Gown {color}",
    ],
    'dupatta': [
        "Phulkari Dupatta {color}",
        "Banarasi Dupatta {color}",
        "Chiffon Dupatta {color}",
        "Silk Dupatta {color}",
        "Embroidered Dupatta {color}",
        "Cotton Dupatta {color}",
        "Net Dupatta {color}",
    ],
}

COLORS = [
    'Red', 'Maroon', 'Pink', 'Peach', 'Lavender', 'Purple', 'Blue', 'Navy', 
    'Teal', 'Green', 'Mint', 'Yellow', 'Orange', 'Rust', 'Coral', 'Beige',
    'Gold', 'Silver', 'Black', 'White', 'Champagne', 'Magenta', 'Emerald',
    'Sky Blue', 'Royal Blue', 'Wine', 'Mustard', 'Coral', 'Rose Gold',
]

FABRICS = {
    'saree': ['silk', 'banarasi silk', 'chiffon', 'georgette', 'cotton', 'organza', 'linen', 'chanderi', 'bandhani', 'tissue'],
    'kurti': ['cotton', 'silk', 'georgette', 'rayon', 'crepe', 'linen'],
    'lehenga': ['silk', 'velvet', 'georgette', 'chiffon', 'sequin', 'net'],
    'salwar_suit': ['silk', 'cotton', 'georgette', 'chiffon', 'rayon'],
    'gown': ['satin', 'silk', 'crepe', 'net', 'velvet', 'chiffon'],
    'dupatta': ['silk', 'chiffon', 'cotton', 'net', 'velvet', 'banarasi'],
}

OCCASIONS = ['wedding', 'party', 'festival', 'office', 'casual']

# Price ranges by category (in INR)
PRICE_RANGES = {
    'saree': (1500, 25000),
    'kurti': (500, 8000),
    'lehenga': (3000, 40000),
    'salwar_suit': (1000, 12000),
    'gown': (2000, 20000),
    'dupatta': (300, 5000),
}

# Nepal-specific additions
NEPALI_DESIGNERS = [
    "Pashmina Style", "Kagaj", "Nepathya", "Butwal", "Bhaktapur", 
    "Patan", "Lalitpur", "Baneshwor", "Thamel", "New Road"
]

NEPALI_STYLES = [
    "Newari", "Maithili", "Bhotia", "Gurung", "Sherpa", 
    "Tamang", "Rai", "Limbu", "Newari Traditional"
]

IMAGES = {
    'saree': [
        "https://images.unsplash.com/photo-1610030469983-98e5e6eb48f8?auto=format&fit=crop&q=80&w=800",
        "https://images.unsplash.com/photo-1583391733958-d25e07fac662?auto=format&fit=crop&q=80&w=800",
        "https://images.unsplash.com/photo-1617347455192-38dd4892c906?auto=format&fit=crop&q=80&w=800",
        "https://images.unsplash.com/photo-1558232977-a8a5b2e3e5c9?auto=format&fit=crop&q=80&w=800"
    ],
    'kurti': [
        "https://images.unsplash.com/photo-1564585222527-c2777a5bc6cb?auto=format&fit=crop&q=80&w=800",
        "https://images.unsplash.com/photo-1596450514735-111a2fe02935?auto=format&fit=crop&q=80&w=800",
        "https://images.unsplash.com/photo-1583391733958-d25e07fac662?auto=format&fit=crop&q=80&w=800"
    ],
    'lehenga': [
        "https://images.unsplash.com/photo-1595777457583-95e059d581b8?auto=format&fit=crop&q=80&w=800",
        "https://images.unsplash.com/photo-1605763240000-7e93b172d754?auto=format&fit=crop&q=80&w=800",
        "https://images.unsplash.com/photo-1566174053879-31528523f8ae?auto=format&fit=crop&q=80&w=800"
    ],
    'salwar_suit': [
        "https://images.unsplash.com/photo-1610030469983-98e5e6eb48f8?auto=format&fit=crop&q=80&w=800",
        "https://images.unsplash.com/photo-1596450514735-111a2fe02935?auto=format&fit=crop&q=80&w=800"
    ],
    'gown': [
        "https://images.unsplash.com/photo-1566174053879-31528523f8ae?auto=format&fit=crop&q=80&w=800",
        "https://images.unsplash.com/photo-1595777457583-95e059d581b8?auto=format&fit=crop&q=80&w=800",
        "https://images.unsplash.com/photo-1605763240000-7e93b172d754?auto=format&fit=crop&q=80&w=800"
    ],
    'dupatta': [
        "https://images.unsplash.com/photo-1617347455192-38dd4892c906?auto=format&fit=crop&q=80&w=800"
    ]
}

def get_image(category):
    urls = IMAGES.get(category, IMAGES['saree'])
    return random.choice(urls)



def generate_description(name, color, fabric, occasion):
    """Generate a product description."""
    return f"{name} in {color.lower()} {fabric}. Beautiful {occasion} wear with premium quality fabric and elegant design. Perfect for special occasions."


def get_myntra_url(name, category):
    """Generate Myntra search URL."""
    query = name.replace(' ', '%20')
    return f"https://www.myntra.com/{category}?rawQuery={query}"


def generate_catalog(num_products=200):
    """Generate a catalog with specified number of products."""
    
    products = []
    product_id = 1
    
    # Calculate how many products per category
    per_category = num_products // len(TEMPLATES)
    
    for category, templates in TEMPLATES.items():
        
        for _ in range(per_category):
            # Select random template
            template = random.choice(templates)
            
            # Select random color
            color = random.choice(COLORS)
            
            # Generate name
            name = template.format(color=color)
            
            # Select random fabric
            fabric = random.choice(FABRICS.get(category, ['cotton']))
            
            # Select random occasion
            occasion = random.choice(OCCASIONS)
            
            # Generate price
            price_min, price_max = PRICE_RANGES.get(category, (1000, 10000))
            price = random.randint(price_min, price_max)
            
            # Create product
            product = {
                'id': product_id,
                'name': name,
                'category': category,
                'color': color.lower(),
                'fabric': fabric,
                'occasion': occasion,
                'price_inr': price,
                'description': generate_description(name, color, fabric, occasion),
                'myntra_search_url': get_myntra_url(name, category),
                'image_url': get_image(category),
            }
            
            products.append(product)
            product_id += 1
    
    # Add some Nepal-specific products
    for _ in range(30):
        category = random.choice(list(TEMPLATES.keys()))
        designer = random.choice(NEPALI_DESIGNERS)
        style = random.choice(NEPALI_STYLES)
        color = random.choice(COLORS)
        
        name = f"{designer} {style} {category.title()}"
        
        product = {
            'id': product_id,
            'name': name,
            'category': category,
            'color': color.lower(),
            'fabric': random.choice(FABRICS.get(category, ['cotton'])),
            'occasion': 'festival',
            'price_inr': random.randint(*PRICE_RANGES.get(category, (1000, 10000))),
            'description': f"Nepal-inspired {color.lower()} {category}. Traditional {style} design with authentic craftsmanship.",
            'myntra_search_url': f"https://www.myntra.com/{category}?rawQuery={name.replace(' ', '%20')}",
            'image_url': get_image(category),
        }
        
        products.append(product)
        product_id += 1
    
    return products


def main():
    """Main function."""
    print("Generating StyleFind Catalog...")
    print("="*60)
    
    # Generate 200 products
    products = generate_catalog(200)
    
    # Save to JSON
    output_file = os.path.join(os.path.dirname(__file__), '..', 'data', 'catalog_expanded.json')
    
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(products, f, indent=2, ensure_ascii=False)
    
    print(f"\n✓ Generated {len(products)} products")
    print(f"✓ Saved to: {output_file}")
    
    # Category breakdown
    categories = {}
    for p in products:
        cat = p['category']
        categories[cat] = categories.get(cat, 0) + 1
    
    print("\nCategory breakdown:")
    for cat, count in sorted(categories.items()):
        print(f"  {cat}: {count}")
    
    # Price range
    prices = [p['price_inr'] for p in products]
    print(f"\nPrice range: ₹{min(prices):,} - ₹{max(prices):,}")
    print(f"Average price: ₹{sum(prices)//len(prices):,}")


if __name__ == "__main__":
    main()
