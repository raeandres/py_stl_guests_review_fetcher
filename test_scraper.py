#!/usr/bin/env python3

from scraper import AirbnbReviewScraper
import traceback

def test_scraper():
    scraper = AirbnbReviewScraper()
    url = "https://www.airbnb.com.sg/rooms/1364997919482714933"
    
    print(f"Testing scraper with URL: {url}")
    
    try:
        result = scraper.get_reviews(url, 5)
        print(f"Result: {result}")
    except Exception as e:
        print(f"Error: {e}")
        traceback.print_exc()

if __name__ == "__main__":
    test_scraper()
