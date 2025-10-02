#!/usr/bin/env python3
"""
Test script that runs the Chelsea FC scraper and exports data to CSV
"""

import sys
import os
import csv
import json
from datetime import datetime
import pandas as pd

# Add current directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from chelsea_ticket_scraper import ChelseaTicketScraper
from advanced_scraper import AdvancedChelseaTicketScraper

def export_to_csv(ticket_data, filename="chelsea_ticket_data.csv"):
    """Export ticket data to CSV file"""
    if not ticket_data:
        print("No data to export")
        return False
    
    try:
        # Convert dataclass objects to dictionaries
        data_dicts = []
        for item in ticket_data:
            if hasattr(item, '__dict__'):
                data_dicts.append(item.__dict__)
            else:
                data_dicts.append(item)
        
        # Create DataFrame
        df = pd.DataFrame(data_dicts)
        
        # Export to CSV
        df.to_csv(filename, index=False)
        print(f"✓ Data exported to {filename}")
        print(f"  Rows: {len(df)}")
        print(f"  Columns: {list(df.columns)}")
        
        # Show sample data
        print("\nSample data:")
        print(df.head().to_string())
        
        return True
        
    except ImportError:
        # Fallback to manual CSV creation if pandas not available
        print("Pandas not available, using manual CSV export...")
        return export_to_csv_manual(ticket_data, filename)
    except Exception as e:
        print(f"Error exporting to CSV: {e}")
        return False

def export_to_csv_manual(ticket_data, filename="chelsea_ticket_data.csv"):
    """Manual CSV export without pandas"""
    try:
        if not ticket_data:
            print("No data to export")
            return False
        
        # Get field names from first item
        if hasattr(ticket_data[0], '__dict__'):
            fieldnames = list(ticket_data[0].__dict__.keys())
        else:
            fieldnames = list(ticket_data[0].keys())
        
        with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            writer.writeheader()
            
            for item in ticket_data:
                if hasattr(item, '__dict__'):
                    writer.writerow(item.__dict__)
                else:
                    writer.writerow(item)
        
        print(f"✓ Data exported to {filename}")
        print(f"  Rows: {len(ticket_data)}")
        print(f"  Columns: {fieldnames}")
        
        # Show sample data
        print("\nSample data:")
        for i, item in enumerate(ticket_data[:3]):  # Show first 3 rows
            print(f"Row {i+1}:")
            if hasattr(item, '__dict__'):
                for key, value in item.__dict__.items():
                    print(f"  {key}: {value}")
            else:
                for key, value in item.items():
                    print(f"  {key}: {value}")
            print()
        
        return True
        
    except Exception as e:
        print(f"Error in manual CSV export: {e}")
        return False

def test_basic_scraper():
    """Test basic scraper and export data"""
    print("Testing Basic Scraper...")
    print("=" * 50)
    
    try:
        scraper = ChelseaTicketScraper()
        
        # Fetch page content
        print("1. Fetching page content...")
        soup = scraper.fetch_page_content()
        if not soup:
            print("   ✗ Failed to fetch page content")
            return False
        print("   ✓ Page content fetched successfully")
        
        # Extract ticket data
        print("2. Extracting ticket data...")
        ticket_data = scraper.extract_ticket_data(soup)
        print(f"   Found {len(ticket_data)} ticket entries")
        
        if ticket_data:
            # Export to CSV
            print("3. Exporting data to CSV...")
            success = export_to_csv(ticket_data, "basic_scraper_data.csv")
            if success:
                print("   ✓ Basic scraper test completed successfully")
                return True
            else:
                print("   ✗ Failed to export data")
                return False
        else:
            print("   ⚠ No ticket data extracted")
            print("   This might be normal if the page structure is different")
            return False
        
    except Exception as e:
        print(f"   ✗ Error in basic scraper test: {e}")
        return False

def test_advanced_scraper():
    """Test advanced scraper and export data"""
    print("\nTesting Advanced Scraper...")
    print("=" * 50)
    
    try:
        scraper = AdvancedChelseaTicketScraper(use_selenium=False)  # Test without Selenium first
        
        # Fetch page content
        print("1. Fetching page content...")
        soup = scraper.fetch_page_content()
        if not soup:
            print("   ✗ Failed to fetch page content")
            return False
        print("   ✓ Page content fetched successfully")
        
        # Extract ticket data
        print("2. Extracting ticket data with advanced methods...")
        ticket_data = scraper.extract_ticket_data_advanced(soup)
        print(f"   Found {len(ticket_data)} ticket entries")
        
        if ticket_data:
            # Export to CSV
            print("3. Exporting data to CSV...")
            success = export_to_csv(ticket_data, "advanced_scraper_data.csv")
            if success:
                print("   ✓ Advanced scraper test completed successfully")
                return True
            else:
                print("   ✗ Failed to export data")
                return False
        else:
            print("   ⚠ No ticket data extracted")
            print("   This might be normal if the page structure is different")
            return False
        
    except Exception as e:
        print(f"   ✗ Error in advanced scraper test: {e}")
        return False

def analyze_page_structure():
    """Analyze the page structure to understand what data is available"""
    print("\nAnalyzing Page Structure...")
    print("=" * 50)
    
    try:
        scraper = ChelseaTicketScraper()
        soup = scraper.fetch_page_content()
        
        if not soup:
            print("   ✗ Failed to fetch page for analysis")
            return
        
        print("1. Page title:", soup.title.string if soup.title else "No title found")
        
        # Look for tables
        tables = soup.find_all('table')
        print(f"2. Found {len(tables)} tables")
        
        for i, table in enumerate(tables):
            rows = table.find_all('tr')
            print(f"   Table {i+1}: {len(rows)} rows")
            if rows:
                # Show header row
                header_cells = rows[0].find_all(['th', 'td'])
                headers = [cell.get_text(strip=True) for cell in header_cells]
                print(f"   Headers: {headers}")
                
                # Show first data row
                if len(rows) > 1:
                    data_cells = rows[1].find_all(['td', 'th'])
                    data = [cell.get_text(strip=True) for cell in data_cells]
                    print(f"   Sample data: {data}")
        
        # Look for other data containers
        data_containers = soup.find_all(['div', 'section'], class_=lambda x: x and any(
            keyword in x.lower() for keyword in ['ticket', 'sale', 'fixture', 'match', 'date']
        ))
        print(f"3. Found {len(data_containers)} potential data containers")
        
        # Look for JSON-LD data
        json_scripts = soup.find_all('script', type='application/ld+json')
        print(f"4. Found {len(json_scripts)} JSON-LD scripts")
        
        # Save raw HTML for inspection
        with open("page_source.html", "w", encoding="utf-8") as f:
            f.write(str(soup))
        print("5. Raw HTML saved to page_source.html for inspection")
        
    except Exception as e:
        print(f"   ✗ Error analyzing page structure: {e}")

def main():
    """Main test function"""
    print("Chelsea FC Ticket Scraper - Data Export Test")
    print("=" * 60)
    print(f"Test started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()
    
    # Analyze page structure first
    analyze_page_structure()
    
    # Test basic scraper
    basic_success = test_basic_scraper()
    
    # Test advanced scraper
    advanced_success = test_advanced_scraper()
    
    # Summary
    print("\n" + "=" * 60)
    print("Test Summary:")
    print(f"Basic Scraper: {'✓ SUCCESS' if basic_success else '✗ FAILED'}")
    print(f"Advanced Scraper: {'✓ SUCCESS' if advanced_success else '✗ FAILED'}")
    
    if basic_success or advanced_success:
        print("\n✓ Data extraction successful!")
        print("Check the generated CSV files:")
        if basic_success:
            print("  - basic_scraper_data.csv")
        if advanced_success:
            print("  - advanced_scraper_data.csv")
        print("\nAlso check page_source.html to see the raw page structure")
    else:
        print("\n✗ No data extracted. This could mean:")
        print("  - The page structure is different than expected")
        print("  - The page requires JavaScript to load content")
        print("  - There might be anti-bot measures")
        print("\nTry running with Selenium: python test_and_export.py --selenium")
    
    return basic_success or advanced_success

if __name__ == "__main__":
    # Check for Selenium flag
    use_selenium = '--selenium' in sys.argv
    
    if use_selenium:
        print("Running with Selenium support...")
        # You can modify the advanced scraper test to use Selenium here
    
    success = main()
    sys.exit(0 if success else 1)
