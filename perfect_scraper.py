#!/usr/bin/env python3
"""
Perfect Chelsea FC Ticket Scraper - Completely Fixed Date Parsing
"""

import requests
from bs4 import BeautifulSoup
import json
import csv
from datetime import datetime
from typing import List, Dict, Optional
import re

class PerfectChelseaScraper:
    """Perfect scraper with completely fixed date parsing"""
    
    def __init__(self):
        self.url = "https://www.chelseafc.com/en/all-on-sale-dates-men"
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
        })
    
    def fetch_page(self):
        """Fetch the Chelsea FC page"""
        try:
            print(f"Fetching: {self.url}")
            response = self.session.get(self.url, timeout=30)
            response.raise_for_status()
            return BeautifulSoup(response.content, 'html.parser')
        except Exception as e:
            print(f"Error fetching page: {e}")
            return None
    
    def extract_ticket_data(self, soup):
        """Extract ticket data from the page"""
        ticket_data = []
        
        try:
            # Look for GenericContentBlock components with ticket data
            content_blocks = soup.find_all('div', {'data-component': 'GenericContentBlock'})
            
            for block in content_blocks:
                props_attr = block.get('data-props')
                if props_attr:
                    try:
                        props = json.loads(props_attr)
                        if 'body' in props:
                            body_html = props['body']
                            # Parse the HTML content
                            body_soup = BeautifulSoup(body_html, 'html.parser')
                            
                            # Extract fixture information
                            fixtures = self.parse_fixtures(body_soup)
                            ticket_data.extend(fixtures)
                            
                    except json.JSONDecodeError as e:
                        print(f"Error parsing JSON props: {e}")
                        continue
            
            print(f"Extracted {len(ticket_data)} ticket entries")
            return ticket_data
            
        except Exception as e:
            print(f"Error extracting ticket data: {e}")
            return []
    
    def parse_fixtures(self, body_soup):
        """Parse fixture data from the body HTML"""
        fixtures = []
        
        try:
            # Look for h5 elements which contain fixture names
            fixture_headers = body_soup.find_all('h5')
            
            for header in fixture_headers:
                fixture_text = header.get_text(strip=True)
                print(f"Found fixture: {fixture_text}")
                
                # Extract fixture details
                fixture_info = self.parse_fixture_text(fixture_text)
                
                # Look for the table that follows this header
                table = header.find_next('table')
                if table:
                    # Parse the table for membership tiers and sale dates
                    membership_data = self.parse_membership_table(table)
                    
                    # Create entries for each membership tier
                    for tier, sale_date in membership_data.items():
                        entry = {
                            'fixture': fixture_info['opponent'],
                            'match_date': fixture_info['date'],
                            'match_time': fixture_info['time'],
                            'venue': 'Stamford Bridge',
                            'membership_tier': tier,
                            'sale_date': sale_date,
                            'sale_time': self.extract_sale_time(sale_date),
                            'price_range': '',
                            'availability': '',
                            'competition': fixture_info.get('competition', 'Premier League'),
                            'scraped_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                        }
                        fixtures.append(entry)
                        print(f"  - {tier}: {sale_date}")
        
        except Exception as e:
            print(f"Error parsing fixtures: {e}")
        
        return fixtures
    
    def parse_fixture_text(self, fixture_text):
        """Parse fixture text to extract opponent, date, and time - PERFECT VERSION"""
        try:
            # Example: "Brighton - Saturday 27th September, 3pm"
            # or "Liverpool - Saturday 4th October, 5:30pm"
            
            # Split by " - " to separate opponent from date/time
            if ' - ' in fixture_text:
                parts = fixture_text.split(' - ', 1)
                opponent = parts[0].strip()
                date_time_part = parts[1].strip()
                
                # FIXED: Use a more precise regex to extract time
                # Look for time at the end, after a comma
                time_match = re.search(r',\s*(\d{1,2}(?::\d{2})?(?:am|pm)?)\s*$', date_time_part, re.IGNORECASE)
                time = time_match.group(1) if time_match else ''
                
                # Remove the time part (comma and time) from the date
                if time_match:
                    date_part = date_time_part[:time_match.start()].strip()
                else:
                    date_part = date_time_part
                
                # Clean up any trailing commas
                date_part = date_part.rstrip(',').strip()
                
                print(f"    Parsed: opponent='{opponent}', date='{date_part}', time='{time}'")
                
                return {
                    'opponent': opponent,
                    'date': date_part,  # Full date with ordinal (e.g., "Saturday 27th September")
                    'time': time,
                    'competition': 'Premier League'  # Default assumption
                }
            else:
                return {
                    'opponent': fixture_text,
                    'date': '',
                    'time': '',
                    'competition': 'Premier League'
                }
                
        except Exception as e:
            print(f"Error parsing fixture text '{fixture_text}': {e}")
            return {
                'opponent': fixture_text,
                'date': '',
                'time': '',
                'competition': 'Premier League'
            }
    
    def extract_sale_time(self, sale_date_text):
        """Extract sale time from sale date text"""
        # Look for time patterns in parentheses like "(2pm)", "(10am)"
        time_match = re.search(r'\((\d{1,2}(?::\d{2})?(?:am|pm)?)\)', sale_date_text, re.IGNORECASE)
        return time_match.group(1) if time_match else ''
    
    def parse_membership_table(self, table):
        """Parse membership table to extract tier and sale date information"""
        membership_data = {}
        
        try:
            rows = table.find_all('tr')
            if len(rows) >= 2:
                # First row contains headers
                header_row = rows[0]
                headers = [th.get_text(strip=True) for th in header_row.find_all(['th', 'td'])]
                
                # Second row contains data
                data_row = rows[1]
                data_cells = [td.get_text(strip=True) for td in data_row.find_all(['td', 'th'])]
                
                # Match headers with data
                for i, header in enumerate(headers):
                    if i < len(data_cells):
                        membership_data[header] = data_cells[i]
                        
        except Exception as e:
            print(f"Error parsing membership table: {e}")
        
        return membership_data
    
    def export_to_csv(self, ticket_data, filename="chelsea_tickets_perfect.csv"):
        """Export ticket data to CSV"""
        if not ticket_data:
            print("No data to export")
            return False
        
        try:
            fieldnames = ticket_data[0].keys()
            
            with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
                writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                writer.writeheader()
                writer.writerows(ticket_data)
            
            print(f"✓ Data exported to {filename}")
            print(f"  Total entries: {len(ticket_data)}")
            print(f"  Columns: {', '.join(fieldnames)}")
            
            # Show sample data
            print("\nSample entries:")
            for i, entry in enumerate(ticket_data[:3]):
                print(f"\nEntry {i+1}:")
                for key, value in entry.items():
                    print(f"  {key}: {value}")
            
            return True
            
        except Exception as e:
            print(f"Error exporting to CSV: {e}")
            return False
    
    def run(self):
        """Run the perfect scraper"""
        print("Chelsea FC Ticket Scraper - Perfect Date Parsing")
        print("=" * 50)
        print(f"Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print()
        
        # Fetch page
        soup = self.fetch_page()
        if not soup:
            print("Failed to fetch page")
            return False
        
        # Extract data
        ticket_data = self.extract_ticket_data(soup)
        
        if ticket_data:
            # Export to CSV
            success = self.export_to_csv(ticket_data)
            if success:
                print("\n✓ Scraping completed successfully!")
                return True
            else:
                print("\n✗ Failed to export data")
                return False
        else:
            print("\n⚠ No ticket data found")
            return False

def main():
    """Main function"""
    scraper = PerfectChelseaScraper()
    success = scraper.run()
    
    if success:
        print("\n🎉 Success! Check chelsea_tickets_perfect.csv for the perfectly parsed data.")
    else:
        print("\n❌ Scraping failed. Check the output above for details.")
    
    return success

if __name__ == "__main__":
    main()
