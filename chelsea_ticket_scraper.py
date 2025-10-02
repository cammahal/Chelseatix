#!/usr/bin/env python3
"""
Chelsea FC Ticket On-Sale Dates Scraper

This script monitors Chelsea FC's ticket on-sale dates webpage for new fixtures
and ticket release information across all membership tiers.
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

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('chelsea_scraper.log'),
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

class ChelseaTicketScraper:
    """Main scraper class for Chelsea FC ticket on-sale dates"""
    
    def __init__(self, config_file: str = "config.json"):
        self.url = "https://www.chelseafc.com/en/all-on-sale-dates-men"
        self.config_file = config_file
        self.data_file = "ticket_data.json"
        self.config = self.load_config()
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
        })
        
    def load_config(self) -> Dict:
        """Load configuration from JSON file"""
        default_config = {
            "check_interval_minutes": 30,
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
    
    def fetch_page_content(self) -> Optional[BeautifulSoup]:
        """Fetch and parse the Chelsea FC on-sale dates page"""
        try:
            logger.info(f"Fetching page: {self.url}")
            response = self.session.get(self.url, timeout=30)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            logger.info("Successfully fetched and parsed page content")
            return soup
            
        except requests.RequestException as e:
            logger.error(f"Error fetching page: {e}")
            return None
        except Exception as e:
            logger.error(f"Unexpected error: {e}")
            return None
    
    def extract_ticket_data(self, soup: BeautifulSoup) -> List[TicketSaleInfo]:
        """Extract ticket sale information from the parsed HTML"""
        ticket_data = []
        
        try:
            # Look for common table structures or data containers
            # This will need to be adjusted based on the actual HTML structure
            
            # Try to find tables first
            tables = soup.find_all('table')
            if tables:
                logger.info(f"Found {len(tables)} tables on the page")
                for table in tables:
                    rows = table.find_all('tr')
                    for row in rows[1:]:  # Skip header row
                        cells = row.find_all(['td', 'th'])
                        if len(cells) >= 6:  # Adjust based on actual structure
                            try:
                                ticket_info = TicketSaleInfo(
                                    fixture=cells[0].get_text(strip=True),
                                    date=cells[1].get_text(strip=True),
                                    time=cells[2].get_text(strip=True),
                                    venue=cells[3].get_text(strip=True),
                                    membership_tier=cells[4].get_text(strip=True),
                                    sale_date=cells[5].get_text(strip=True),
                                    sale_time=cells[6].get_text(strip=True) if len(cells) > 6 else "",
                                    price_range=cells[7].get_text(strip=True) if len(cells) > 7 else "",
                                    availability=cells[8].get_text(strip=True) if len(cells) > 8 else ""
                                )
                                ticket_data.append(ticket_info)
                            except Exception as e:
                                logger.warning(f"Error parsing row: {e}")
                                continue
            
            # If no tables found, look for other data structures
            if not ticket_data:
                logger.info("No tables found, looking for other data structures...")
                
                # Look for divs with specific classes or data attributes
                data_containers = soup.find_all(['div', 'section'], class_=lambda x: x and any(
                    keyword in x.lower() for keyword in ['ticket', 'sale', 'fixture', 'match', 'date']
                ))
                
                for container in data_containers:
                    # Extract text and try to parse structured data
                    text_content = container.get_text(strip=True)
                    if any(keyword in text_content.lower() for keyword in ['vs', 'v', 'ticket', 'sale']):
                        logger.info(f"Found potential data container: {text_content[:100]}...")
                        # Add custom parsing logic here based on actual structure
            
            # If still no data, look for JSON-LD or other structured data
            if not ticket_data:
                json_scripts = soup.find_all('script', type='application/ld+json')
                for script in json_scripts:
                    try:
                        data = json.loads(script.string)
                        logger.info(f"Found JSON-LD data: {type(data)}")
                        # Parse JSON-LD data if it contains ticket information
                    except:
                        continue
            
            logger.info(f"Extracted {len(ticket_data)} ticket sale entries")
            return ticket_data
            
        except Exception as e:
            logger.error(f"Error extracting ticket data: {e}")
            return []
    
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
        current_hashes = {item.hash_id for item in current_data}
        
        for item in current_data:
            if item.hash_id not in existing_data:
                new_entries.append(item)
                logger.info(f"New ticket sale detected: {item.fixture} - {item.membership_tier}")
        
        return new_entries
    
    def send_email_notification(self, new_entries: List[TicketSaleInfo]):
        """Send email notification for new ticket sales"""
        if not self.config['email_notifications']['enabled']:
            return
        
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
        if not self.config['webhook_notifications']['enabled']:
            return
        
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
        logger.info("Starting ticket sale check...")
        
        # Fetch page content
        soup = self.fetch_page_content()
        if not soup:
            logger.error("Failed to fetch page content")
            return
        
        # Extract ticket data
        current_data = self.extract_ticket_data(soup)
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
            self.send_email_notification(new_entries)
            self.send_webhook_notification(new_entries)
            
            # Save updated data
            self.save_data(current_data)
        else:
            logger.info("No new ticket sales detected")
            # Still save data to update any changes
            self.save_data(current_data)
    
    def start_monitoring(self):
        """Start continuous monitoring"""
        logger.info("Starting Chelsea FC ticket monitoring...")
        logger.info(f"Check interval: {self.config['check_interval_minutes']} minutes")
        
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

def main():
    """Main function"""
    scraper = ChelseaTicketScraper()
    scraper.start_monitoring()

if __name__ == "__main__":
    main()
