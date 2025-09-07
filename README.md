# Airbnb Review Scraper

Compliant web scraping backend service for extracting Airbnb reviews with built-in rate limiting, error recovery, and MongoDB storage.

## Features

- **Robots.txt Compliance**: Checks and respects Airbnb's robots.txt
- **Rate Limiting**: 3-second delays between requests
- **Headless Browser**: Selenium runs in headless mode for server deployment
- **Error Recovery**: Graceful handling of network issues and page changes
- **MongoDB Storage**: Persistent storage of scraped reviews
- **Docker Deployment**: Complete containerized setup

## Setup

### Local Development
```bash
pip install -r requirements.txt
```

### Docker (Recommended)
```bash
docker-compose up --build
```

## Configuration

Database settings are configured in `.env` file:
```
MONGO_HOST=mongodb
MONGO_PORT=27017
MONGO_DB=airbnb_reviews
MONGO_COLLECTION=reviews
MONGO_USERNAME=admin
MONGO_PASSWORD=password123
```

## API Endpoints

### Scrape Reviews
POST to `http://localhost:8000/scrape-reviews`:
```json
{
  "listing_url": "https://www.airbnb.com/rooms/12345",
  "max_reviews": 20
}
```

### Get Saved Reviews
GET `http://localhost:8000/reviews?listing_url=https://www.airbnb.com/rooms/12345`

## Response Format

```json
{
  "reviews": [
    {
      "reviewer": "John Doe",
      "date": "December 2024",
      "text": "Great place to stay!"
    }
  ],
  "count": 1,
  "status": "success",
  "document_id": "507f1f77bcf86cd799439011",
  "compliance_note": "Scraped with respect to robots.txt and rate limiting"
}
```

## Services

- **Web API**: FastAPI service on port 8000
- **MongoDB**: Database service on port 27017
- **Data Persistence**: Reviews stored with timestamps and metadata

## Compliance Notes

This scraper is designed to be respectful of Airbnb's servers and terms:
- Implements mandatory delays between requests
- Checks robots.txt before scraping
- Uses headless browser for minimal resource usage
- Includes comprehensive error handling
- Stores data for analysis without repeated scraping
