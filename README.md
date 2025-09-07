# Airbnb Review Scraper

Compliant web scraping backend service for extracting Airbnb reviews with built-in rate limiting and error recovery.

## Compliance Features

- **Robots.txt Compliance**: Checks and respects Airbnb's robots.txt
- **Rate Limiting**: 3-second delays between requests
- **Headless Browser**: Selenium runs in headless mode for server deployment
- **Error Recovery**: Graceful handling of network issues and page changes

## Setup

**Install venv:**
 ```bash
  python3 -m venv _venv 
  ``` 

**Running virtual environment:**
  **Activate**
 ```bash
  source venv/bin/activate
  ```
  **Deactivate**
 ```bash
  source venv/bin/deactivate
  ``` 

```bash
pip install -r requirements.txt
```

## Run

### Local
```bash
python main.py
```

### Docker
```bash
docker-compose up --build
```

## Usage

POST to `http://localhost:8000/scrape-reviews`:

```json
{
  "listing_url": "https://www.airbnb.com/rooms/12345",
  "max_reviews": 20
}
```

**Note**: Max reviews limited to 100 for compliance.

## Response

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
  "compliance_note": "Scraped with respect to robots.txt and rate limiting"
}
```

## Compliance Notes

This scraper is designed to be respectful of Airbnb's servers and terms:
- Implements mandatory delays between requests
- Checks robots.txt before scraping
- Uses headless browser for minimal resource usage
- Includes comprehensive error handling
