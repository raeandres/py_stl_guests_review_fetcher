from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from scraper import AirbnbReviewScraper
import uvicorn
import logging

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Airbnb Review Scraper",
    description="Compliant web scraper for Airbnb reviews with rate limiting and error recovery"
)
scraper = AirbnbReviewScraper()

class ScrapeRequest(BaseModel):
    listing_url: str
    max_reviews: int = 20

@app.post("/scrape-reviews")
async def scrape_reviews(request: ScrapeRequest):
    """Scrape Airbnb reviews with compliance checks"""
    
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
        
        logger.info(f"Successfully scraped {len(reviews)} reviews")
        return {
            "reviews": reviews, 
            "count": len(reviews),
            "status": "success",
            "compliance_note": "Scraped with respect to robots.txt and rate limiting"
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Unexpected error: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

@app.get("/")
async def root():
    return {
        "message": "Airbnb Review Scraper API",
        "compliance": "Respects robots.txt and implements rate limiting",
        "endpoints": {
            "POST /scrape-reviews": "Scrape reviews from Airbnb listing"
        }
    }

@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "airbnb-review-scraper"}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
