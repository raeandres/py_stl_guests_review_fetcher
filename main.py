from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from scraper import AirbnbReviewScraper
from database import ReviewDatabase
import uvicorn
import logging
from contextlib import asynccontextmanager

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Global database instance
db = None

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    global db
    try:
        db = ReviewDatabase()
        logger.info("Database connection established")
    except Exception as e:
        logger.error(f"Failed to connect to database: {e}")
    
    yield
    
    # Shutdown
    if db:
        db.close()
        logger.info("Database connection closed")

app = FastAPI(
    title="Airbnb Review Scraper",
    description="Compliant web scraper for Airbnb reviews with MongoDB storage",
    lifespan=lifespan
)
scraper = AirbnbReviewScraper()

class ScrapeRequest(BaseModel):
    listing_url: str
    max_reviews: int = 20

@app.post("/scrape-reviews")
async def scrape_reviews(request: ScrapeRequest):
    """Scrape Airbnb reviews and save to database"""
    
    # Validate URL - support international Airbnb domains
    if not (request.listing_url.startswith('https://www.airbnb.com') or 
            'airbnb.com' in request.listing_url):
        raise HTTPException(status_code=400, detail="Invalid Airbnb URL")
    
    # Validate max_reviews
    if request.max_reviews > 100:
        raise HTTPException(status_code=400, detail="Max reviews limited to 100 for compliance")
    
    logger.info(f"Scraping reviews from: {request.listing_url}")
    
    try:
        reviews = scraper.get_reviews(request.listing_url, request.max_reviews)
        
        if isinstance(reviews, dict) and 'error' in reviews:
            logger.error(f"Scraping error: {reviews['error']}")
            raise HTTPException(status_code=500, detail=reviews['error'])
        
        # Save to database
        if db:
            try:
                document_id = db.save_reviews(request.listing_url, reviews)
                logger.info(f"Successfully scraped and saved {len(reviews)} reviews")
                
                return {
                    "reviews": reviews, 
                    "count": len(reviews),
                    "status": "success",
                    "document_id": document_id,
                    "compliance_note": "Scraped with respect to robots.txt and rate limiting"
                }
            except Exception as e:
                logger.error(f"Database save error: {e}")
                # Still return reviews even if database save fails
                return {
                    "reviews": reviews, 
                    "count": len(reviews),
                    "status": "success_no_db",
                    "warning": "Reviews scraped but not saved to database",
                    "compliance_note": "Scraped with respect to robots.txt and rate limiting"
                }
        else:
            return {
                "reviews": reviews, 
                "count": len(reviews),
                "status": "success_no_db",
                "warning": "Database not available",
                "compliance_note": "Scraped with respect to robots.txt and rate limiting"
            }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Unexpected error: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

@app.get("/reviews")
async def get_saved_reviews(listing_url: str = None, limit: int = 100):
    """Retrieve saved reviews from database"""
    if not db:
        raise HTTPException(status_code=503, detail="Database not available")
    
    try:
        reviews = db.get_reviews(listing_url, limit)
        return {
            "reviews": reviews,
            "count": len(reviews),
            "status": "success"
        }
    except Exception as e:
        logger.error(f"Database retrieval error: {e}")
        raise HTTPException(status_code=500, detail="Failed to retrieve reviews")

@app.get("/")
async def root():
    return {
        "message": "Airbnb Review Scraper API with MongoDB",
        "compliance": "Respects robots.txt and implements rate limiting",
        "database": "MongoDB for persistent storage",
        "endpoints": {
            "POST /scrape-reviews": "Scrape and save reviews from Airbnb listing",
            "GET /reviews": "Retrieve saved reviews from database"
        }
    }

@app.get("/health")
async def health_check():
    db_status = "connected" if db else "disconnected"
    return {
        "status": "healthy", 
        "service": "airbnb-review-scraper",
        "database": db_status
    }

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
