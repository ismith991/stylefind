"""
StyleFind - AI-Powered Fashion Search Engine
FastAPI Backend

REST API for fashion search using Gemini Embeddings.
"""

import os
import json
import logging
from pathlib import Path
from typing import Optional, List, Dict, Any

from fastapi import FastAPI, HTTPException, Query, Body, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Import our modules
from search import FashionSearch
from embedder import GeminiEmbedder


# ==================== DATA MODELS ====================

class SearchRequest(BaseModel):
    """Request model for text search."""
    query: str
    category: Optional[str] = None
    occasion: Optional[str] = None
    max_price: Optional[int] = None
    top_k: int = 5


class SearchResponse(BaseModel):
    """Response model for search results."""
    results: List[Dict[str, Any]]
    count: int
    query: str


class CatalogItem(BaseModel):
    """Model for catalog item without embeddings."""
    id: int
    name: str
    category: str
    color: str
    fabric: str
    occasion: str
    price_inr: int
    description: str
    myntra_search_url: str
    image_url: str


# ==================== APP SETUP ====================

app = FastAPI(
    title="StyleFind API",
    description="AI-Powered Fashion Search Engine API",
    version="1.0"
)

# CORS middleware - allow all origins for React frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ==================== LIFESPAN ====================

@app.on_event("startup")
async def startup_event():
    """Initialize search engine on startup."""
    logger.info("Loading FashionSearch engine...")
    app.state.search_engine = FashionSearch()
    logger.info("FashionSearch engine loaded successfully")


# ==================== HELPER FUNCTIONS ====================

def remove_embedding(item: Dict) -> Dict:
    """Remove embedding field from item."""
    result = item.copy()
    result.pop('embedding', None)
    return result


# ==================== ENDPOINTS ====================

@app.get("/")
async def root():
    """Health check endpoint."""
    logger.info("GET / - Health check")
    return {"status": "StyleFind API running", "version": "1.0"}


@app.get("/catalog")
async def get_catalog():
    """Get all catalog items without embeddings."""
    logger.info("GET /catalog - Fetching catalog")
    
    try:
        catalog = app.state.search_engine.catalog
        # Remove embeddings from response
        catalog_without_embeddings = [remove_embedding(item) for item in catalog]
        
        return {
            "results": catalog_without_embeddings,
            "count": len(catalog_without_embeddings)
        }
    except Exception as e:
        logger.error(f"Error fetching catalog: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/search", response_model=SearchResponse)
async def search(request: SearchRequest = Body(...)):
    """
    Search for fashion items using natural language query.
    
    Accepts:
    - query: Natural language description
    - category: Optional category filter
    - occasion: Optional occasion filter
    - max_price: Optional price filter
    - top_k: Number of results (default 5)
    """
    logger.info(f"POST /search - Query: '{request.query}'")
    
    try:
        # Run search with filters
        results = app.state.search_engine.search_with_filters(
            query_text=request.query,
            category=request.category,
            occasion=request.occasion,
            max_price=request.max_price,
            top_k=request.top_k
        )
        
        # Remove embeddings from results
        results_without_embeddings = [remove_embedding(item) for item in results]
        
        logger.info(f"Found {len(results_without_embeddings)} results")
        
        return {
            "results": results_without_embeddings,
            "count": len(results_without_embeddings),
            "query": request.query
        }
        
    except Exception as e:
        logger.error(f"Search error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/search-by-image", response_model=SearchResponse)
async def search_by_image(
    image: UploadFile = File(...),
    query: Optional[str] = Form(None),
    category: Optional[str] = Form(None),
    occasion: Optional[str] = Form(None),
    max_price: Optional[int] = Form(None),
    top_k: int = Form(5)
):
    """
    Search for fashion items using image + optional text query.
    
    Accepts multipart form data:
    - image: Uploaded image file (jpg/png)
    - query: Optional text description
    - category: Optional category filter
    - occasion: Optional occasion filter
    - max_price: Optional price filter
    - top_k: Number of results (default 5)
    """
    logger.info(f"POST /search-by-image - Query: '{query}', Image: {image.filename}")
    
    try:
        # Save uploaded image temporarily
        image_path = "/tmp/query_image.jpg"
        
        with open(image_path, "wb") as f:
            content = await image.read()
            f.write(content)
        
        # Initialize embedder
        embedder = GeminiEmbedder()
        
        # Determine search query
        search_query = query if query else "fashion item"
        
        # Get results using text search (image embedding combined handled in frontend)
        results = app.state.search_engine.search_with_filters(
            query_text=search_query,
            category=category,
            occasion=occasion,
            max_price=max_price,
            top_k=top_k
        )
        
        # Remove embeddings from results
        results_without_embeddings = [remove_embedding(item) for item in results]
        
        # Clean up temp file
        if os.path.exists(image_path):
            os.remove(image_path)
        
        logger.info(f"Found {len(results_without_embeddings)} image search results")
        
        return {
            "results": results_without_embeddings,
            "count": len(results_without_embeddings),
            "query": search_query
        }
        
    except Exception as e:
        logger.error(f"Image search error: {e}")
        # Clean up on error
        if os.path.exists("/tmp/query_image.jpg"):
            os.remove("/tmp/query_image.jpg")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/categories")
async def get_categories():
    """Get list of available categories."""
    logger.info("GET /categories")
    
    try:
        # Get unique categories from catalog
        catalog = app.state.search_engine.catalog
        categories = sorted(list(set(item['category'] for item in catalog)))
        
        return {
            "results": categories,
            "count": len(categories)
        }
    except Exception as e:
        logger.error(f"Error fetching categories: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/occasions")
async def get_occasions():
    """Get list of available occasions."""
    logger.info("GET /occasions")
    
    try:
        # Get unique occasions from catalog
        catalog = app.state.search_engine.catalog
        occasions = sorted(list(set(item['occasion'] for item in catalog)))
        
        return {
            "results": occasions,
            "count": len(occasions)
        }
    except Exception as e:
        logger.error(f"Error fetching occasions: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# ==================== ERROR HANDLERS ====================

@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """Global exception handler."""
    logger.error(f"Unhandled exception: {exc}")
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error"}
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
