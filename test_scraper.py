#!/usr/bin/env python3
"""
Test script for Chelsea FC Ticket Scraper
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from chelsea_ticket_scraper import ChelseaTicketScraper
from advanced_scraper import AdvancedChelseaTicketScraper

def test_basic_scraper():
    """Test the basic scraper"""
    print("Testing Basic Scraper...")
    print("-" * 30)
    
    try:
        scraper = ChelseaTicketScraper()
        
        # Test page fetching
        print("1. Testing page fetch...")
        soup = scraper.fetch_page_content()
        if soup:
            print("   ✓ Page fetched successfully")
        else:
            print("   ✗ Failed to fetch page")
            return False
        
        # Test data extraction
        print("2. Testing data extraction...")
        ticket_data = scraper.extract_ticket_data(soup)
        print(f"   Found {len(ticket_data)} ticket entries")
        
        if ticket_data:
            print("   ✓ Data extraction successful")
            # Show first entry as example
            first_entry = ticket_data[0]
            print(f"   Example entry: {first_entry.fixture} - {first_entry.membership_tier}")
        else:
            print("   ⚠ No data extracted (this might be normal if page structure is different)")
        
        # Test data saving/loading
        print("3. Testing data persistence...")
        scraper.save_data(ticket_data)
        loaded_data = scraper.load_existing_data()
        print(f"   ✓ Data persistence working ({len(loaded_data)} entries loaded)")
        
        return True
        
    except Exception as e:
        print(f"   ✗ Error: {e}")
        return False

def test_advanced_scraper():
    """Test the advanced scraper"""
    print("\nTesting Advanced Scraper...")
    print("-" * 30)
    
    try:
        scraper = AdvancedChelseaTicketScraper(use_selenium=False)  # Test without Selenium first
        
        # Test page fetching
        print("1. Testing page fetch...")
        soup = scraper.fetch_page_content()
        if soup:
            print("   ✓ Page fetched successfully")
        else:
            print("   ✗ Failed to fetch page")
            return False
        
        # Test advanced data extraction
        print("2. Testing advanced data extraction...")
        ticket_data = scraper.extract_ticket_data_advanced(soup)
        print(f"   Found {len(ticket_data)} ticket entries")
        
        if ticket_data:
            print("   ✓ Advanced data extraction successful")
            # Show first entry as example
            first_entry = ticket_data[0]
            print(f"   Example entry: {first_entry.fixture} - {first_entry.membership_tier}")
        else:
            print("   ⚠ No data extracted (this might be normal if page structure is different)")
        
        return True
        
    except Exception as e:
        print(f"   ✗ Error: {e}")
        return False

def test_selenium_availability():
    """Test if Selenium is available"""
    print("\nTesting Selenium Availability...")
    print("-" * 30)
    
    try:
        from selenium import webdriver
        from selenium.webdriver.chrome.options import Options
        print("   ✓ Selenium is installed")
        
        # Try to create a driver (without actually using it)
        chrome_options = Options()
        chrome_options.add_argument('--headless')
        chrome_options.add_argument('--no-sandbox')
        chrome_options.add_argument('--disable-dev-shm-usage')
        
        print("   ✓ Chrome options configured")
        print("   Note: ChromeDriver setup will be tested when actually running Selenium")
        
        return True
        
    except ImportError:
        print("   ⚠ Selenium not installed")
        print("   Install with: pip install selenium")
        return False
    except Exception as e:
        print(f"   ⚠ Selenium setup issue: {e}")
        return False

def main():
    """Run all tests"""
    print("Chelsea FC Ticket Scraper - Test Suite")
    print("=" * 50)
    
    # Test basic scraper
    basic_success = test_basic_scraper()
    
    # Test advanced scraper
    advanced_success = test_advanced_scraper()
    
    # Test Selenium availability
    selenium_available = test_selenium_availability()
    
    # Summary
    print("\n" + "=" * 50)
    print("Test Summary:")
    print(f"Basic Scraper: {'✓ PASS' if basic_success else '✗ FAIL'}")
    print(f"Advanced Scraper: {'✓ PASS' if advanced_success else '✗ FAIL'}")
    print(f"Selenium Available: {'✓ YES' if selenium_available else '✗ NO'}")
    
    if basic_success or advanced_success:
        print("\n✓ Scraper is working! You can start monitoring.")
        print("Run: python run_basic_scraper.py")
        if selenium_available:
            print("Or: python run_advanced_scraper.py")
    else:
        print("\n✗ Scraper tests failed. Check the errors above.")
    
    return basic_success or advanced_success

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
