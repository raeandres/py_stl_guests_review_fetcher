import os
from pymongo import MongoClient
from datetime import datetime
import logging
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger(__name__)

class ReviewDatabase:
    def __init__(self):
        self.client = None
        self.db = None
        self.collection = None
        self.connect()
    
    def connect(self):
        """Connect to MongoDB"""
        try:
            mongo_host = os.getenv('MONGO_HOST', 'localhost')
            mongo_port = int(os.getenv('MONGO_PORT', 27017))
            mongo_username = os.getenv('MONGO_USERNAME')
            mongo_password = os.getenv('MONGO_PASSWORD')
            mongo_db = os.getenv('MONGO_DB', 'airbnb_reviews')
            
            if mongo_username and mongo_password:
                connection_string = f"mongodb://{mongo_username}:{mongo_password}@{mongo_host}:{mongo_port}/"
            else:
                connection_string = f"mongodb://{mongo_host}:{mongo_port}/"
            
            self.client = MongoClient(connection_string)
            self.db = self.client[mongo_db]
            self.collection = self.db[os.getenv('MONGO_COLLECTION', 'reviews')]
            
            # Test connection
            self.client.admin.command('ping')
            logger.info("Connected to MongoDB successfully")
            
        except Exception as e:
            logger.error(f"Failed to connect to MongoDB: {e}")
            raise
    
    def save_reviews(self, listing_url: str, reviews: list) -> str:
        """Save reviews to database"""
        try:
            document = {
                'listing_url': listing_url,
                'reviews': reviews,
                'total_reviews': len(reviews),
                'scraped_at': datetime.utcnow(),
                'status': 'completed'
            }
            
            result = self.collection.insert_one(document)
            logger.info(f"Saved {len(reviews)} reviews to database with ID: {result.inserted_id}")
            return str(result.inserted_id)
            
        except Exception as e:
            logger.error(f"Failed to save reviews: {e}")
            raise
    
    def get_reviews(self, listing_url: str = None, limit: int = 100):
        """Retrieve reviews from database"""
        try:
            query = {}
            if listing_url:
                query['listing_url'] = listing_url
            
            cursor = self.collection.find(query).limit(limit).sort('scraped_at', -1)
            return list(cursor)
            
        except Exception as e:
            logger.error(f"Failed to retrieve reviews: {e}")
            raise
    
    def close(self):
        """Close database connection"""
        if self.client:
            self.client.close()
