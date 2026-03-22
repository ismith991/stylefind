import os
import sys
import logging

# Set up logging to stdout
logging.basicConfig(level=logging.INFO, stream=sys.stdout)
logger = logging.getLogger("DEBUG")

logger.info("1. Start script")
try:
    logger.info("2. Importing numpy")
    import numpy as np
    logger.info("3. Importing search")
    from search import FashionSearch
    logger.info("4. Importing embedder")
    from embedder import GeminiEmbedder
    
    logger.info("5. Initializing FashionSearch")
    search = FashionSearch()
    logger.info("6. Done initializing FashionSearch")
    
    logger.info("7. Initializing GeminiEmbedder")
    emb = GeminiEmbedder()
    logger.info("8. Done initializing GeminiEmbedder")
    
    logger.info("9. Success!")
except Exception as e:
    logger.error(f"Error: {e}", exc_info=True)
