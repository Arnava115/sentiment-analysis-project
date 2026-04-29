from fastapi import FastAPI, HTTPException, Depends, Request
from fastapi.middleware.cors import CORSMiddleware
from app.models.search import SearchRequest, SearchResponse
from app.services.venue_service import VenueService
from app.services.llm_service import LLMService
from app.utils.cache import CacheManager
from app.utils.config import get_settings
import logging
import time

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s %(levelname)s %(name)s %(message)s')
logger = logging.getLogger(__name__)

# Create FastAPI app
app = FastAPI(
    title="Venue Search Service",
    description="Intelligent venue search using LLM integration",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize services
settings = get_settings()
cache_manager = CacheManager(settings.redis_url)
llm_service = LLMService(settings.llm_provider, settings.openai_api_key, settings.anthropic_api_key)
venue_service = VenueService(settings.venue_api_url, cache_manager)

@app.middleware("http")
async def log_requests(request: Request, call_next):
    logger.info(f"Incoming request: {request.method} {request.url}")
    start_time = time.time()
    try:
        response = await call_next(request)
    except Exception as exc:
        logger.exception(f"Exception during request: {request.method} {request.url}")
        raise
    process_time = (time.time() - start_time) * 1000
    logger.info(f"Completed {request.method} {request.url} in {process_time:.2f}ms with status {response.status_code}")
    return response

@app.get("/health")
async def health_check():
    logger.info("Health check endpoint called.")
    return {"status": "healthy", "service": "venue-search-service"}

@app.post("/search", response_model=SearchResponse)
async def search_venues(request: SearchRequest):
    logger.info(f"/search endpoint called with query: {request.query}")
    start_time = time.time()
    try:
        enhanced_params = await llm_service.enhance_search_query(request.query)
        venues = await venue_service.search_venues(enhanced_params, limit=request.limit or 20, offset=request.offset or 0)
        ranked_venues = await llm_service.rank_venues(request.query, venues)
        elapsed = (time.time() - start_time) * 1000
        logger.info(f"Search completed for query '{request.query}' in {elapsed:.2f}ms, {len(ranked_venues)} venues returned.")
        return SearchResponse(
            query=request.query,
            venues=ranked_venues,
            total_count=len(ranked_venues),
            enhanced_query=' '.join(enhanced_params.keywords) if enhanced_params.keywords else None,
            search_time_ms=elapsed
        )
    except Exception as e:
        logger.exception(f"Error processing /search request: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Search failed: {str(e)}")

@app.get("/")
async def root():
    logger.info("Root endpoint called.")
    return {
        "service": "Venue Search Service",
        "version": "1.0.0",
        "endpoints": {
            "search": "/search",
            "health": "/health",
            "docs": "/docs"
        }
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host=settings.host,
        port=settings.port,
        reload=settings.debug
    ) 