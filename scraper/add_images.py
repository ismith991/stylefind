"""
Fashion Image Fetcher
Uses multiple free sources to get fashion images for the demo.
"""

import requests
import json
import os
import random
import re

# Free image sources
UNSPLASH_SEARCH = "https://api.unsplash.com/search/photos"
PEXELS_SEARCH = "https://api.pexels.com/v1/search"

# Fallback: curated fashion image URLs from various sources
FALLBACK_IMAGES = {
    'saree': [
        "https://images.unsplash.com/photo-1610030469983-98e550d6193c?w=400",
        "https://images.unsplash.com/photo-1595039838779-f3780873afdd?w=400",
        "https://images.unsplash.com/photo-1583391723519-bf4c4a4c4c4c?w=400",
    ],
    'kurti': [
        "https://images.unsplash.com/photo-1594938298603-c8148c4dae35?w=400",
        "https://images.unsplash.com/photo-1596755094514-f87e34085b2c?w=400",
    ],
    'lehenga': [
        "https://images.unsplash.com/photo-1617127365659-c47fa864d8bc?w=400",
        "https://images.unsplash.com/photo-1583846783214-2f0ff6f2b331?w=400",
    ],
    'gown': [
        "https://images.unsplash.com/photo-1595777457583-95e059d581b8?w=400",
        "https://images.unsplash.com/photo-1566174053879-31528523f8ae?w=400",
    ],
    'salwar_suit': [
        "https://images.unsplash.com/photo-1598556776374-0efc720a13ce?w=400",
    ],
    'dupatta': [
        "https://images.unsplash.com/photo-1583391723519-bf4c4a4c4c4c?w=400",
    ],
}

# More diverse fashion images
FASHION_IMAGES = [
    # Indian ethnic wear
    "https://images.unsplash.com/photo-1583391723519-bf4c4a4c4c4c?w=400",
    "https://images.unsplash.com/photo-1617127365659-c47fa864d8bc?w=400",
    "https://images.unsplash.com/photo-1566174053879-31528523f8ae?w=400",
    "https://images.unsplash.com/photo-1595777457583-95e059d581b8?w=400",
    "https://images.unsplash.com/photo-1595039838779-f3780873afdd?w=400",
    "https://images.unsplash.com/photo-1610030469983-98e550d6193c?w=400",
    # General fashion
    "https://images.unsplash.com/photo-1509631179647-0177331693ae?w=400",
    "https://images.unsplash.com/photo-1515886657613-9f3515b0c78f?w=400",
    "https://images.unsplash.com/photo-1529139574466-a302c27e3844?w=400",
    "https://images.unsplash.com/photo-1496747611176-843222e1e57c?w=400",
    "https://images.unsplash.com/photo-1485968579580-b6d095142e6e?w=400",
    "https://images.unsplash.com/photo-1469334031218-e382a71b716b?w=400",
    # Dresses and ethnic
    "https://images.unsplash.com/photo-1572804013309-59a88b7e92f1?w=400",
    "https://images.unsplash.com/photo-1539008835657-9e8e9680c956?w=400",
    "https://images.unsplash.com/photo-1594631252845-29fc4cc8cde9?w=400",
    "https://images.unsplash.com/photo-1605763240004-7e93b172d754?w=400",
    "https://images.unsplash.com/photo-1598556776374-0efc720a13ce?w=400",
    # More variety
    "https://images.unsplash.com/photo-1594938298603-c8148c4dae35?w=400",
    "https://images.unsplash.com/photo-1596755094514-f87e34085b2c?w=400",
    "https://images.unsplash.com/photo-1583846783214-2f0ff6f2b331?w=400",
    "https://images.unsplash.com/photo-1612423284934-2850a4ea6b0f?w=400",
    "https://images.unsplash.com/photo-1609342122563-a43ac8917a3a?w=400",
]


def get_fashion_image(category, index=0):
    """Get a fashion image URL for the category."""
    
    # Try category-specific images first
    if category in FALLBACK_IMAGES:
        images = FALLBACK_IMAGES[category]
        return images[index % len(images)]
    
    # Fallback to random fashion image
    return random.choice(FASHION_IMAGES)


def add_images_to_catalog():
    """Add images to the catalog."""
    
    print("Adding images to catalog...")
    
    # Load catalog
    catalog_file = os.path.join(os.path.dirname(__file__), '..', 'data', 'catalog.json')
    
    with open(catalog_file, 'r', encoding='utf-8') as f:
        catalog = json.load(f)
    
    # Add images to each product
    category_counts = {}
    
    for product in catalog:
        category = product['category']
        
        # Track count per category for variety
        if category not in category_counts:
            category_counts[category] = 0
        
        # Get image based on category and count
        image_url = get_fashion_image(category, category_counts[category])
        
        product['image_url'] = image_url
        
        # Also update the image field in description for consistency
        category_counts[category] += 1
    
    # Save updated catalog
    print(f"Added images to {len(catalog)} products")
    
    with open(catalog_file, 'w', encoding='utf-8') as f:
        json.dump(catalog, f, indent=2, ensure_ascii=False)
    
    print("✓ Catalog updated with images")
    
    # Show sample
    print("\nSample products with images:")
    for i in range(min(3, len(catalog))):
        p = catalog[i]
        print(f"  {p['name'][:40]}...")
        print(f"    Image: {p['image_url'][:60]}...")


def main():
    """Main function."""
    print("Fashion Image Fetcher for StyleFind")
    print("="*60)
    add_images_to_catalog()


if __name__ == "__main__":
    main()
