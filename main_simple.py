from fastapi import FastAPI, HTTPException
from scraper import AirbnbReviewScraper
import uvicorn
import json

app = FastAPI(title="Airbnb Review Scraper")
scraper = AirbnbReviewScraper()

@app.post("/scrape-reviews")
async def scrape_reviews(request: dict):
    """Scrape Airbnb reviews from listing URL"""
    listing_url = request.get('listing_url')
    max_reviews = request.get('max_reviews', 20)
    
    if not listing_url or not listing_url.startswith('https://www.airbnb.com'):
        raise HTTPException(status_code=400, detail="Invalid Airbnb URL")
    
    reviews = scraper.get_reviews(listing_url, max_reviews)
    
    if isinstance(reviews, dict) and 'error' in reviews:
        raise HTTPException(status_code=500, detail=reviews['error'])
    
    return {"reviews": reviews, "count": len(reviews)}

@app.get("/")
async def root():
    return {"message": "Airbnb Review Scraper API"}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
