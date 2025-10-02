#!/usr/bin/env python3
"""
Simple test script for Chelsea FC scraper - exports to CSV without pandas
"""

import sys
import os
import csv
import json
from datetime import datetime

# Add current directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from chelsea_ticket_scraper import ChelseaTicketScraper

def export_to_csv_simple(ticket_data, filename="chelsea_tickets.csv"):
    """Simple CSV export without pandas"""
    if not ticket_data:
        print("No data to export")
        return False
    
    try:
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
        print(f"  Total entries: {len(ticket_data)}")
        print(f"  Columns: {', '.join(fieldnames)}")
        
        # Show first few entries
        print("\nFirst few entries:")
        for i, item in enumerate(ticket_data[:3]):
            print(f"\nEntry {i+1}:")
            if hasattr(item, '__dict__'):
                for key, value in item.__dict__.items():
                    print(f"  {key}: {value}")
            else:
                for key, value in item.items():
                    print(f"  {key}: {value}")
        
        return True
        
    except Exception as e:
        print(f"Error exporting to CSV: {e}")
        return False

def main():
    """Main test function"""
    print("Chelsea FC Ticket Scraper - Simple Test")
    print("=" * 50)
    print(f"Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()
    
    try:
        # Create scraper
        print("1. Creating scraper...")
        scraper = ChelseaTicketScraper()
        print("   ✓ Scraper created")
        
        # Fetch page
        print("2. Fetching Chelsea FC page...")
        soup = scraper.fetch_page_content()
        if not soup:
            print("   ✗ Failed to fetch page")
            return False
        print("   ✓ Page fetched successfully")
        
        # Extract data
        print("3. Extracting ticket data...")
        ticket_data = scraper.extract_ticket_data(soup)
        print(f"   Found {len(ticket_data)} entries")
        
        if ticket_data:
            # Export to CSV
            print("4. Exporting to CSV...")
            success = export_to_csv_simple(ticket_data, "chelsea_tickets.csv")
            
            if success:
                print("\n✓ Test completed successfully!")
                print("Check the file: chelsea_tickets.csv")
                return True
            else:
                print("\n✗ Failed to export data")
                return False
        else:
            print("   ⚠ No data extracted")
            print("   This might be normal if the page structure is different")
            
            # Let's also save the raw HTML for inspection
            print("5. Saving raw HTML for inspection...")
            with open("page_source.html", "w", encoding="utf-8") as f:
                f.write(str(soup))
            print("   ✓ Raw HTML saved to page_source.html")
            
            return False
        
    except Exception as e:
        print(f"✗ Error: {e}")
        return False

if __name__ == "__main__":
    success = main()
    if success:
        print("\n🎉 Success! Check chelsea_tickets.csv for the extracted data.")
    else:
        print("\n❌ Test failed. Check the output above for details.")
        print("You can also inspect page_source.html to see the page structure.")
    
    sys.exit(0 if success else 1)
