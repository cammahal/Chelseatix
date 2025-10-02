#!/usr/bin/env python3
"""
Advanced Chelsea FC Ticket Scraper with Selenium Support

This script provides enhanced scraping capabilities for dynamic content
and better handling of JavaScript-rendered pages.
"""

import requests
from bs4 import BeautifulSoup
import json
import time
import logging
from datetime import datetime, timedelta
from typing import List, Dict, Optional
import hashlib
import os
from dataclasses import dataclass, asdict
import schedule
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

# Optional Selenium imports (install with: pip install selenium)
try:
    from selenium import webdriver
    from selenium.webdriver.chrome.options import Options
    from selenium.webdriver.common.by import By
    from selenium.webdriver.support.ui import WebDriverWait
    from selenium.webdriver.support import expected_conditions as EC
    from selenium.common.exceptions import TimeoutException, WebDriverException
    SELENIUM_AVAILABLE = True
except ImportError:
    SELENIUM_AVAILABLE = False
    print("Selenium not available. Install with: pip install selenium")

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('chelsea_advanced_scraper.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

@dataclass
class TicketSaleInfo:
    """Data class for ticket sale information"""
    fixture: str
    date: str
    time: str
    venue: str
    membership_tier: str
    sale_date: str
    sale_time: str
    price_range: str
    availability: str
    hash_id: str = ""

    def __post_init__(self):
        """Generate unique hash for this ticket sale info"""
        content = f"{self.fixture}{self.date}{self.membership_tier}{self.sale_date}"
        self.hash_id = hashlib.md5(content.encode()).hexdigest()

class AdvancedChelseaTicketScraper:
    """Advanced scraper with Selenium support for dynamic content"""
    
    def __init__(self, config_file: str = "config.json", use_selenium: bool = False):
        self.url = "https://www.chelseafc.com/en/all-on-sale-dates-men"
        self.config_file = config_file
        self.data_file = "ticket_data.json"
        self.config = self.load_config()
        self.use_selenium = use_selenium and SELENIUM_AVAILABLE
        self.driver = None
        
        if self.use_selenium:
            self.setup_selenium()
        else:
            self.setup_requests()
    
    def setup_requests(self):
        """Setup requests session"""
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
        })
    
    def setup_selenium(self):
        """Setup Selenium WebDriver"""
        if not SELENIUM_AVAILABLE:
            logger.error("Selenium not available. Falling back to requests.")
            self.use_selenium = False
            self.setup_requests()
            return
        
        try:
            chrome_options = Options()
            chrome_options.add_argument('--headless')  # Run in background
            chrome_options.add_argument('--no-sandbox')
            chrome_options.add_argument('--disable-dev-shm-usage')
            chrome_options.add_argument('--disable-gpu')
            chrome_options.add_argument('--window-size=1920,1080')
            chrome_options.add_argument('--user-agent=Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36')
            
            self.driver = webdriver.Chrome(options=chrome_options)
            logger.info("Selenium WebDriver initialized successfully")
            
        except Exception as e:
            logger.error(f"Failed to initialize Selenium: {e}")
            logger.info("Falling back to requests")
            self.use_selenium = False
            self.setup_requests()
    
    def load_config(self) -> Dict:
        """Load configuration from JSON file"""
        default_config = {
            "check_interval_minutes": 30,
            "use_selenium": False,
            "selenium_wait_timeout": 10,
            "email_notifications": {
                "enabled": False,
                "smtp_server": "smtp.gmail.com",
                "smtp_port": 587,
                "sender_email": "",
                "sender_password": "",
                "recipient_emails": []
            },
            "webhook_notifications": {
                "enabled": False,
                "webhook_url": ""
            }
        }
        
        if os.path.exists(self.config_file):
            try:
                with open(self.config_file, 'r') as f:
                    config = json.load(f)
                # Merge with defaults
                for key, value in default_config.items():
                    if key not in config:
                        config[key] = value
                return config
            except Exception as e:
                logger.error(f"Error loading config: {e}")
                return default_config
        else:
            # Create default config file
            with open(self.config_file, 'w') as f:
                json.dump(default_config, f, indent=2)
            logger.info(f"Created default config file: {self.config_file}")
            return default_config
    
    def fetch_page_content_selenium(self) -> Optional[BeautifulSoup]:
        """Fetch page content using Selenium"""
        try:
            logger.info(f"Fetching page with Selenium: {self.url}")
            self.driver.get(self.url)
            
            # Wait for page to load
            wait = WebDriverWait(self.driver, self.config.get('selenium_wait_timeout', 10))
            
            # Wait for common elements that indicate the page has loaded
            try:
                wait.until(EC.presence_of_element_located((By.TAG_NAME, "body")))
            except TimeoutException:
                logger.warning("Page load timeout, proceeding anyway")
            
            # Get page source and parse with BeautifulSoup
            page_source = self.driver.page_source
            soup = BeautifulSoup(page_source, 'html.parser')
            
            logger.info("Successfully fetched page content with Selenium")
            return soup
            
        except Exception as e:
            logger.error(f"Error fetching page with Selenium: {e}")
            return None
    
    def fetch_page_content_requests(self) -> Optional[BeautifulSoup]:
        """Fetch page content using requests"""
        try:
            logger.info(f"Fetching page with requests: {self.url}")
            response = self.session.get(self.url, timeout=30)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            logger.info("Successfully fetched page content with requests")
            return soup
            
        except requests.RequestException as e:
            logger.error(f"Error fetching page with requests: {e}")
            return None
        except Exception as e:
            logger.error(f"Unexpected error: {e}")
            return None
    
    def fetch_page_content(self) -> Optional[BeautifulSoup]:
        """Fetch page content using the configured method"""
        if self.use_selenium and self.driver:
            return self.fetch_page_content_selenium()
        else:
            return self.fetch_page_content_requests()
    
    def extract_ticket_data_advanced(self, soup: BeautifulSoup) -> List[TicketSaleInfo]:
        """Advanced ticket data extraction with multiple strategies"""
        ticket_data = []
        
        try:
            # Strategy 1: Look for tables with ticket data
            tables = soup.find_all('table')
            logger.info(f"Found {len(tables)} tables on the page")
            
            for i, table in enumerate(tables):
                logger.info(f"Processing table {i+1}")
                rows = table.find_all('tr')
                
                # Try to identify header row
                header_row = None
                for row in rows:
                    cells = row.find_all(['th', 'td'])
                    cell_texts = [cell.get_text(strip=True).lower() for cell in cells]
                    if any(keyword in ' '.join(cell_texts) for keyword in ['fixture', 'match', 'opponent', 'date', 'time', 'ticket', 'sale']):
                        header_row = row
                        break
                
                if header_row:
                    logger.info(f"Found header row in table {i+1}")
                    # Process data rows
                    data_rows = rows[rows.index(header_row)+1:] if header_row in rows else rows[1:]
                    
                    for row in data_rows:
                        cells = row.find_all(['td', 'th'])
                        if len(cells) >= 4:  # Minimum expected columns
                            try:
                                # Extract data based on common patterns
                                ticket_info = self.parse_ticket_row(cells)
                                if ticket_info:
                                    ticket_data.append(ticket_info)
                            except Exception as e:
                                logger.warning(f"Error parsing row: {e}")
                                continue
            
            # Strategy 2: Look for structured data (JSON-LD, microdata)
            if not ticket_data:
                ticket_data.extend(self.extract_structured_data(soup))
            
            # Strategy 3: Look for specific CSS classes or IDs
            if not ticket_data:
                ticket_data.extend(self.extract_by_css_selectors(soup))
            
            # Strategy 4: Text-based extraction
            if not ticket_data:
                ticket_data.extend(self.extract_by_text_patterns(soup))
            
            logger.info(f"Extracted {len(ticket_data)} ticket sale entries")
            return ticket_data
            
        except Exception as e:
            logger.error(f"Error extracting ticket data: {e}")
            return []
    
    def parse_ticket_row(self, cells) -> Optional[TicketSaleInfo]:
        """Parse a table row into TicketSaleInfo"""
        try:
            # Common patterns for ticket data
            cell_texts = [cell.get_text(strip=True) for cell in cells]
            
            # Look for fixture name (usually contains vs, v, or team names)
            fixture = ""
            for text in cell_texts:
                if any(indicator in text.lower() for indicator in ['vs', 'v ', 'v.', 'against', 'v']):
                    fixture = text
                    break
            
            if not fixture and len(cell_texts) > 0:
                fixture = cell_texts[0]  # Assume first column is fixture
            
            # Look for date patterns
            date = ""
            time_str = ""
            for text in cell_texts:
                if any(pattern in text for pattern in ['/', '-', 'Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']):
                    if ':' in text or 'am' in text.lower() or 'pm' in text.lower():
                        time_str = text
                    else:
                        date = text
            
            # Look for membership tier
            membership_tier = ""
            for text in cell_texts:
                if any(tier in text.lower() for tier in ['membership', 'tier', 'season', 'member', 'general', 'public']):
                    membership_tier = text
                    break
            
            # Look for sale date
            sale_date = ""
            sale_time = ""
            for text in cell_texts:
                if 'sale' in text.lower() or 'on sale' in text.lower():
                    sale_date = text
                    break
            
            return TicketSaleInfo(
                fixture=fixture,
                date=date,
                time=time_str,
                venue="Stamford Bridge",  # Default for Chelsea
                membership_tier=membership_tier,
                sale_date=sale_date,
                sale_time=sale_time,
                price_range="",
                availability=""
            )
            
        except Exception as e:
            logger.warning(f"Error parsing ticket row: {e}")
            return None
    
    def extract_structured_data(self, soup: BeautifulSoup) -> List[TicketSaleInfo]:
        """Extract data from structured markup (JSON-LD, microdata)"""
        ticket_data = []
        
        try:
            # Look for JSON-LD scripts
            json_scripts = soup.find_all('script', type='application/ld+json')
            for script in json_scripts:
                try:
                    data = json.loads(script.string)
                    logger.info(f"Found JSON-LD data: {type(data)}")
                    # Parse based on schema.org Event or similar structures
                except:
                    continue
            
            # Look for microdata
            events = soup.find_all(attrs={'itemtype': lambda x: x and 'Event' in x})
            for event in events:
                # Extract event data from microdata
                pass
                
        except Exception as e:
            logger.warning(f"Error extracting structured data: {e}")
        
        return ticket_data
    
    def extract_by_css_selectors(self, soup: BeautifulSoup) -> List[TicketSaleInfo]:
        """Extract data using CSS selectors"""
        ticket_data = []
        
        try:
            # Common selectors for ticket data
            selectors = [
                '.ticket-sale',
                '.fixture',
                '.match',
                '.on-sale',
                '[data-ticket]',
                '[data-fixture]',
                '.ticket-info',
                '.sale-date'
            ]
            
            for selector in selectors:
                elements = soup.select(selector)
                if elements:
                    logger.info(f"Found {len(elements)} elements with selector: {selector}")
                    # Process elements
                    break
                    
        except Exception as e:
            logger.warning(f"Error extracting by CSS selectors: {e}")
        
        return ticket_data
    
    def extract_by_text_patterns(self, soup: BeautifulSoup) -> List[TicketSaleInfo]:
        """Extract data using text pattern matching"""
        ticket_data = []
        
        try:
            # Get all text content
            text_content = soup.get_text()
            
            # Look for patterns like "vs Team Name" or "v Team Name"
            import re
            fixture_patterns = [
                r'vs\s+([A-Za-z\s]+)',
                r'v\s+([A-Za-z\s]+)',
                r'against\s+([A-Za-z\s]+)'
            ]
            
            for pattern in fixture_patterns:
                matches = re.findall(pattern, text_content, re.IGNORECASE)
                for match in matches:
                    logger.info(f"Found potential fixture: {match}")
                    # Create basic ticket info
                    ticket_info = TicketSaleInfo(
                        fixture=f"vs {match.strip()}",
                        date="",
                        time="",
                        venue="Stamford Bridge",
                        membership_tier="",
                        sale_date="",
                        sale_time="",
                        price_range="",
                        availability=""
                    )
                    ticket_data.append(ticket_info)
            
        except Exception as e:
            logger.warning(f"Error extracting by text patterns: {e}")
        
        return ticket_data
    
    def load_existing_data(self) -> Dict[str, TicketSaleInfo]:
        """Load existing ticket data from file"""
        if os.path.exists(self.data_file):
            try:
                with open(self.data_file, 'r') as f:
                    data = json.load(f)
                return {item['hash_id']: TicketSaleInfo(**item) for item in data}
            except Exception as e:
                logger.error(f"Error loading existing data: {e}")
                return {}
        return {}
    
    def save_data(self, data: List[TicketSaleInfo]):
        """Save ticket data to file"""
        try:
            with open(self.data_file, 'w') as f:
                json.dump([asdict(item) for item in data], f, indent=2)
            logger.info(f"Saved {len(data)} ticket entries to {self.data_file}")
        except Exception as e:
            logger.error(f"Error saving data: {e}")
    
    def detect_new_entries(self, current_data: List[TicketSaleInfo], 
                          existing_data: Dict[str, TicketSaleInfo]) -> List[TicketSaleInfo]:
        """Detect new ticket sale entries"""
        new_entries = []
        
        for item in current_data:
            if item.hash_id not in existing_data:
                new_entries.append(item)
                logger.info(f"New ticket sale detected: {item.fixture} - {item.membership_tier}")
        
        return new_entries
    
    def send_notifications(self, new_entries: List[TicketSaleInfo]):
        """Send all configured notifications"""
        if not new_entries:
            return
        
        # Email notifications
        if self.config['email_notifications']['enabled']:
            self.send_email_notification(new_entries)
        
        # Webhook notifications
        if self.config['webhook_notifications']['enabled']:
            self.send_webhook_notification(new_entries)
    
    def send_email_notification(self, new_entries: List[TicketSaleInfo]):
        """Send email notification for new ticket sales"""
        try:
            email_config = self.config['email_notifications']
            
            msg = MIMEMultipart()
            msg['From'] = email_config['sender_email']
            msg['To'] = ', '.join(email_config['recipient_emails'])
            msg['Subject'] = f"New Chelsea FC Ticket Sales Available ({len(new_entries)} new entries)"
            
            body = "New Chelsea FC ticket sales have been detected:\n\n"
            for entry in new_entries:
                body += f"Fixture: {entry.fixture}\n"
                body += f"Date: {entry.date} at {entry.time}\n"
                body += f"Venue: {entry.venue}\n"
                body += f"Membership Tier: {entry.membership_tier}\n"
                body += f"Sale Date: {entry.sale_date} at {entry.sale_time}\n"
                if entry.price_range:
                    body += f"Price Range: {entry.price_range}\n"
                body += f"Availability: {entry.availability}\n"
                body += "-" * 50 + "\n"
            
            msg.attach(MIMEText(body, 'plain'))
            
            with smtplib.SMTP(email_config['smtp_server'], email_config['smtp_port']) as server:
                server.starttls()
                server.login(email_config['sender_email'], email_config['sender_password'])
                server.send_message(msg)
            
            logger.info(f"Email notification sent for {len(new_entries)} new entries")
            
        except Exception as e:
            logger.error(f"Error sending email notification: {e}")
    
    def send_webhook_notification(self, new_entries: List[TicketSaleInfo]):
        """Send webhook notification for new ticket sales"""
        try:
            webhook_data = {
                "timestamp": datetime.now().isoformat(),
                "new_entries_count": len(new_entries),
                "entries": [asdict(entry) for entry in new_entries]
            }
            
            response = requests.post(
                self.config['webhook_notifications']['webhook_url'],
                json=webhook_data,
                timeout=10
            )
            response.raise_for_status()
            
            logger.info(f"Webhook notification sent for {len(new_entries)} new entries")
            
        except Exception as e:
            logger.error(f"Error sending webhook notification: {e}")
    
    def run_check(self):
        """Run a single check for new ticket sales"""
        logger.info("Starting advanced ticket sale check...")
        
        # Fetch page content
        soup = self.fetch_page_content()
        if not soup:
            logger.error("Failed to fetch page content")
            return
        
        # Extract ticket data
        current_data = self.extract_ticket_data_advanced(soup)
        if not current_data:
            logger.warning("No ticket data extracted from page")
            return
        
        # Load existing data
        existing_data = self.load_existing_data()
        
        # Detect new entries
        new_entries = self.detect_new_entries(current_data, existing_data)
        
        if new_entries:
            logger.info(f"Found {len(new_entries)} new ticket sale entries!")
            
            # Send notifications
            self.send_notifications(new_entries)
            
            # Save updated data
            self.save_data(current_data)
        else:
            logger.info("No new ticket sales detected")
            # Still save data to update any changes
            self.save_data(current_data)
    
    def start_monitoring(self):
        """Start continuous monitoring"""
        logger.info("Starting advanced Chelsea FC ticket monitoring...")
        logger.info(f"Check interval: {self.config['check_interval_minutes']} minutes")
        logger.info(f"Using Selenium: {self.use_selenium}")
        
        # Schedule the check
        schedule.every(self.config['check_interval_minutes']).minutes.do(self.run_check)
        
        # Run initial check
        self.run_check()
        
        # Keep running
        try:
            while True:
                schedule.run_pending()
                time.sleep(60)  # Check every minute for scheduled tasks
        except KeyboardInterrupt:
            logger.info("Monitoring stopped by user")
        except Exception as e:
            logger.error(f"Error in monitoring loop: {e}")
        finally:
            if self.driver:
                self.driver.quit()

def main():
    """Main function"""
    import sys
    
    use_selenium = '--selenium' in sys.argv
    scraper = AdvancedChelseaTicketScraper(use_selenium=use_selenium)
    scraper.start_monitoring()

if __name__ == "__main__":
    main()
