"""
Data models for the Airbnb scraper
"""

from dataclasses import dataclass
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, HttpUrl, validator

@dataclass
class Review:
    review_id: str
    reviewer_name: str
    reviewer_avatar: Optional[str]
    review_text: str
    rating: Optional[int]
    review_date: str
    helpful_count: Optional[int] = 0
    response_from_host: Optional[str] = None

@dataclass
class ListingInfo:
    listing_id: str
    title: str
    host_name: str
    location: str
    total_reviews: int
    average_rating: float

# Pydantic models for API
class ScrapeRequest(BaseModel):
    url: HttpUrl
    max_reviews: Optional[int] = 100
    include_responses: Optional[bool] = True
    
    @validator('url')
    def validate_airbnb_url(cls, v):
        if 'airbnb.com' not in str(v):
            raise ValueError('URL must be an Airbnb listing')
        return v

class ScrapeResponse(BaseModel):
    listing_info: Dict[str, Any]
    reviews: List[Dict[str, Any]]
    total_scraped: int
    scraping_time: float
    status: str