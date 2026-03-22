"""
StyleFind - AI-Powered Fashion Search Engine
Streamlit Web Application

A beautiful search interface for Indian women's fashion using Gemini AI embeddings.
"""

import streamlit as st
import os
import tempfile
from search import FashionSearch
from embedder import GeminiEmbedder


# Page configuration
st.set_page_config(
    page_title="StyleFind",
    page_icon="✨",
    layout="wide"
)


# Initialize FashionSearch in cache to load once
@st.cache_resource
def load_search_engine():
    """Load the fashion search engine."""
    return FashionSearch()


# Initialize embedder in cache
@st.cache_resource
def load_embedder():
    """Load the Gemini embedder."""
    return GeminiEmbedder()


# Load search engine and embedder
search_engine = load_search_engine()
embedder = load_embedder()


def main():
    """Main Streamlit application."""
    
    # ==================== HEADER SECTION ====================
    st.title("StyleFind ✨")
    st.markdown("""
    **Discover Indian Fashion with AI** — describe what you want or upload an inspiration photo
    """)
    
    # Colored divider
    st.markdown("---")
    st.markdown(
        '<hr style="border-top: 3px solid #FF6B6B; border-radius: 5px;">',
        unsafe_allow_html=True
    )
    
    # ==================== SEARCH SECTION ====================
    st.markdown("### 🎯 Find Your Perfect Style")
    
    # Two columns for search inputs
    col1, col2 = st.columns([3, 2])
    
    with col1:
        # Text search input
        query_text = st.text_area(
            "Describe what you're looking for...",
            placeholder="e.g. something elegant for a summer wedding, light fabric, not too heavy",
            height=100,
            key="query_text"
        )
        
        # Image upload
        uploaded_image = st.file_uploader(
            "Or upload an inspiration photo (optional)",
            type=['jpg', 'jpeg', 'png'],
            key="uploaded_image"
        )
    
    with col2:
        # Filters
        category_filter = st.selectbox(
            "Category",
            ["All", "saree", "lehenga", "kurti", "salwar_suit", "gown", "dupatta"]
        )
        
        occasion_filter = st.selectbox(
            "Occasion",
            ["All", "wedding", "casual", "festival", "office", "party"]
        )
        
        max_budget = st.slider(
            "Max Budget (₹)",
            min_value=500,
            max_value=25000,
            value=25000,
            step=500
        )
        
        # Search button
        search_button = st.button(
            "🔍 Find My Style",
            use_container_width=True,
            key="search_button"
        )
    
    # ==================== RESULTS SECTION ====================
    
    # Initialize session state for results
    if 'search_results' not in st.session_state:
        st.session_state.search_results = None
    
    # Handle search button click
    if search_button:
        # Check if query or image provided
        if not query_text and not uploaded_image:
            st.warning("⚠️ Please enter a description or upload an image to search")
            return
        
        with st.spinner("Finding your perfect style..."):
            try:
                # Process based on input type
                if uploaded_image:
                    # Save uploaded image temporarily
                    with tempfile.NamedTemporaryFile(delete=False, suffix='.jpg') as tmp_file:
                        tmp_file.write(uploaded_image.getvalue())
                        temp_image_path = tmp_file.name
                    
                    try:
                        # Use combined embedding for image + text
                        search_query = query_text if query_text else "fashion item"
                        results = search_engine.search(
                            search_query,
                            top_k=20
                        )
                        
                        # If there's a query, also get combined results
                        if query_text:
                            # Get text embedding first
                            text_embedding = embedder.embed_text(query_text)
                            
                            # Re-rank results based on text similarity
                            from search import FashionSearch
                            results = search_engine.search_with_filters(
                                query_text,
                                category=None if category_filter == "All" else category_filter,
                                occasion=None if occasion_filter == "All" else occasion_filter,
                                max_price=max_budget,
                                top_k=20
                            )
                    finally:
                        # Clean up temp file
                        if os.path.exists(temp_image_path):
                            os.remove(temp_image_path)
                else:
                    # Text-only search with filters
                    results = search_engine.search_with_filters(
                        query_text,
                        category=None if category_filter == "All" else category_filter,
                        occasion=None if occasion_filter == "All" else occasion_filter,
                        max_price=max_budget,
                        top_k=20
                    )
                
                # Store results in session state
                st.session_state.search_results = results
                
            except Exception as e:
                st.error(f"Error during search: {str(e)}")
                return
    
    # Display results if available
    if st.session_state.search_results:
        results = st.session_state.search_results
        
        if len(results) == 0:
            st.info("😔 No items match your search criteria. Try adjusting your filters or search terms.")
        else:
            st.markdown(f"### ✨ Found {len(results)} matches for your style")
            
            # Display results in grid of 3 columns
            for i in range(0, len(results), 3):
                cols = st.columns(3)
                
                for j, col in enumerate(cols):
                    if i + j < len(results):
                        item = results[i + j]
                        
                        with col:
                            # Result card
                            if item.get('image_url'):
                                st.image(item['image_url'], use_container_width=True)
                                
                            st.markdown(f"**{item['name']}**")
                            
                            # Badges
                            badge_html = f"""
                            <span style="background-color: #E8F5E9; color: #2E7D32; 
                            padding: 2px 8px; border-radius: 4px; font-size: 12px;">
                            {item['category']}
                            </span>
                            <span style="background-color: #FFF3E0; color: #E65100; 
                            padding: 2px 8px; border-radius: 4px; font-size: 12px;">
                            {item['occasion']}
                            </span>
                            """
                            st.markdown(badge_html, unsafe_allow_html=True)
                            
                            # Match percentage progress bar
                            st.progress(int(item['match_percent']))
                            st.markdown(f"**{item['match_percent']}% match**")
                            
                            # Price
                            st.markdown(f"### ₹{item['price_inr']:,}")
                            
                            # Description
                            st.markdown(f"*{item['description']}*")
                            
                            # Fabric and color
                            st.markdown(f"**Fabric:** {item['fabric']}")
                            st.markdown(f"**Color:** {item['color']}")
                            
                            # Myntra button
                            st.link_button(
                                "🛍️ Shop on Myntra",
                                item['myntra_search_url']
                            )
                            
                            st.markdown("---")
    
    # ==================== FOOTER ====================
    st.markdown("---")
    st.markdown("""
    <div style="text-align: center; color: #666; font-size: 12px;">
    <p>StyleFind uses Gemini Embedding 2 AI to understand your style preferences beyond keywords</p>
    <p>Results are curated suggestions. Prices may vary on Myntra.</p>
    </div>
    """, unsafe_allow_html=True)


if __name__ == "__main__":
    main()
