import requests
from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException
import time
import urllib.robotparser

class AirbnbReviewScraper:
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36'
        })
        self.rate_limit_delay = 3  # 3 second delay between requests
        
    def check_robots_txt(self, url: str) -> bool:
        """Check if scraping is allowed per robots.txt"""
        try:
            from urllib.parse import urlparse
            parsed = urlparse(url)
            robots_url = f"{parsed.scheme}://{parsed.netloc}/robots.txt"
            
            rp = urllib.robotparser.RobotFileParser()
            rp.set_url(robots_url)
            rp.read()
            return rp.can_fetch(self.session.headers['User-Agent'], url)
        except:
            return True  # Allow if robots.txt check fails
    
    def get_reviews(self, listing_url: str, max_reviews: int = 20):
        """Scrape reviews from Airbnb listing with compliance checks"""
        
        # Check robots.txt compliance
        if not self.check_robots_txt(listing_url):
            return {'error': 'Scraping not allowed per robots.txt'}
        
        # Rate limiting
        time.sleep(self.rate_limit_delay)
        
        driver = None
        try:
            # Setup headless browser
            options = Options()
            options.add_argument('--headless')
            options.add_argument('--no-sandbox')
            options.add_argument('--disable-dev-shm-usage')
            options.add_argument('--disable-gpu')
            options.add_argument('--window-size=1920,1080')
            
            driver = webdriver.Chrome(options=options)
            driver.set_page_load_timeout(30)
            
            # Navigate with retry logic
            max_retries = 3
            for attempt in range(max_retries):
                try:
                    driver.get(listing_url)
                    break
                except Exception as e:
                    if attempt == max_retries - 1:
                        raise e
                    time.sleep(2)
            
            # Wait for page load
            time.sleep(5)
            
            # Try to find and click "Show all reviews" button
            try:
                show_more_selectors = [
                    "//button[contains(text(), 'Show all')]",
                    "//button[contains(text(), 'reviews')]",
                    "//a[contains(@href, 'reviews')]",
                    "[data-testid='show-all-reviews-button']"
                ]
                
                for selector in show_more_selectors:
                    try:
                        if selector.startswith('//'):
                            element = driver.find_element(By.XPATH, selector)
                        else:
                            element = driver.find_element(By.CSS_SELECTOR, selector)
                        element.click()
                        time.sleep(3)
                        break
                    except:
                        continue
            except:
                pass
            
            # Try multiple approaches to find reviews
            reviews = []
            
            # Approach 1: Look for review containers with specific patterns
            review_selectors = [
                # Target actual review containers, not promotional content
                'div[data-review-id]:has(a[href*="/users/show/"])',  # Reviews with user links
                'div[data-review-id]',  # All review containers
                '[role="listitem"]:has(a[href*="/users/show/"]):has(span[dir="ltr"])',  # List items with user links and text
            ]
            
            for selector in review_selectors:
                try:
                    elements = driver.find_elements(By.CSS_SELECTOR, selector)
                    print(f"Found {len(elements)} elements with selector: {selector}")
                    
                    if elements:
                        for i, element in enumerate(elements[:max_reviews]):
                            review = self._extract_review_from_element(element, i)
                            if review and self._is_valid_review(review):
                                reviews.append(review)
                                print(f"Added valid review: {review['reviewer'][:20]}...")
                            else:
                                if review:
                                    print(f"Filtered out: {review['text'][:50]}...")
                        
                        if reviews:
                            print(f"Successfully extracted {len(reviews)} valid reviews")
                            break
                except Exception as e:
                    print(f"Error with selector {selector}: {e}")
                    continue
            
            # Approach 2: If no structured reviews found, try text extraction
            if not reviews:
                try:
                    page_source = driver.page_source
                    soup = BeautifulSoup(page_source, 'html.parser')
                    
                    # Look for any text that might be reviews
                    text_elements = soup.find_all(['p', 'span', 'div'], string=lambda text: text and len(text.strip()) > 50)
                    
                    for i, element in enumerate(text_elements[:max_reviews]):
                        text = element.get_text(strip=True)
                        if len(text) > 50 and not any(skip in text.lower() for skip in ['cookie', 'privacy', 'terms']):
                            reviews.append({
                                'reviewer': f'Reviewer_{i+1}',
                                'date': 'Date not available',
                                'text': text
                            })
                except:
                    pass
            
            if not reviews:
                return {'error': 'No reviews found on page', 'debug': 'Page loaded but no review content detected'}
            
            return reviews
            
        except TimeoutException:
            return {'error': 'Page load timeout - please try again'}
        except Exception as e:
            return {'error': f'Scraping failed: {str(e)}'}
        finally:
            if driver:
                try:
                    driver.quit()
                except:
                    pass
    
    def _extract_reviewer_name(self, element, index):
        """Extract reviewer name with fallbacks"""
        # Try aria-label from profile link first
        try:
            profile_link = element.find_element(By.CSS_SELECTOR, 'a[aria-label][href*="/users/show/"]')
            name = profile_link.get_attribute('aria-label')
            if name and len(name) > 1 and len(name) < 50:
                return name
        except:
            pass
        
        # Try specific Airbnb selectors
        specific_selectors = [
            'h3.hpipapi',
            'h3[class*="hpipapi"]',
            'h3[elementtiming="LCP-target"]',
            '[id*="review"][id*="title"] h3',
            'div[class*="t9gtck5"] h3'
        ]
        
        for selector in specific_selectors:
            try:
                name_elem = element.find_element(By.CSS_SELECTOR, selector)
                name = name_elem.text.strip()
                if name and len(name) > 1 and len(name) < 50:
                    return name
            except:
                continue
        
        # Fallback to generic selectors
        generic_selectors = ['h3', 'h4', 'h5']
        for selector in generic_selectors:
            try:
                name_elem = element.find_element(By.CSS_SELECTOR, selector)
                name = name_elem.text.strip()
                if (name and 
                    len(name) > 1 and 
                    len(name) < 50 and
                    not any(skip in name.lower() for skip in ['review', 'rating', 'star', 'month', 'year', 'ago'])):
                    return name
            except:
                continue
                
        return f'Reviewer_{index + 1}'
    
    def _extract_date(self, element):
        """Extract review date with fallbacks"""
        selectors = [
            'span[aria-label*="2024"]', 'span[aria-label*="2023"]',
            'time', '[data-testid="review-date"]', '.review-date'
        ]
        for selector in selectors:
            try:
                date_elem = element.find_element(By.CSS_SELECTOR, selector)
                date = date_elem.get_attribute('aria-label') or date_elem.text
                if date:
                    return date.strip()
            except:
                continue
        return 'Date not available'
    
    def _extract_review_text(self, element):
        """Extract review text with fallbacks"""
        # Look for review text in spans with dir="ltr" (common for review text)
        text_selectors = [
            'span[dir="ltr"]',
            '[data-testid="review-text"]',
            '.review-text',
            'div[role="text"]',
            'p'
        ]
        
        for selector in text_selectors:
            try:
                text_elements = element.find_elements(By.CSS_SELECTOR, selector)
                for text_elem in text_elements:
                    text = text_elem.text.strip()
                    # Look for longer text that's likely actual review content
                    if (len(text) > 30 and 
                        not any(skip in text.lower() for skip in [
                            'one of the most loved', 'highly ranked', 'few places in the area',
                            'according to guests', 'based on ratings'
                        ])):
                        return text
            except:
                continue
        return None
    def _extract_review_from_element(self, element, index):
        """Extract review data from any element"""
        try:
            reviewer = self._extract_reviewer_name(element, index)
            date = self._extract_date(element)
            text = self._extract_review_text(element)
            
            if text and len(text) > 10:  # Only return if we have meaningful text
                return {
                    'reviewer': reviewer,
                    'date': date,
                    'text': text
                }
        except:
            pass
    def _is_valid_review(self, review):
        """Check if extracted content is a valid review, not promotional text"""
        if not review:
            return False
            
        text = review.get('text', '').lower()
        reviewer = review.get('reviewer', '').lower()
        
        # Filter out promotional/system messages
        promotional_phrases = [
            'one of the most loved homes',
            'highly ranked based on ratings',
            'few places in the area with',
            'this home is',
            'according to guests',
            'based on ratings, reviews and reliability'
        ]
        
        # Check if it's promotional content
        for phrase in promotional_phrases:
            if phrase in text:
                return False
            
        # Check if reviewer name looks real (not default)
        if reviewer.startswith('reviewer_'):
            return False
            
        # Must have meaningful review text (longer than promotional snippets)
        if len(text) < 30:
            return False
            
        return True
