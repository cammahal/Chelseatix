#!/usr/bin/env python3
"""
Simple runner script for Chelsea FC Ticket Scraper
"""

import sys
import os
import argparse

def main():
    parser = argparse.ArgumentParser(description='Chelsea FC Ticket Scraper')
    parser.add_argument('--mode', choices=['basic', 'advanced', 'test'], 
                       default='basic', help='Scraper mode to use')
    parser.add_argument('--selenium', action='store_true', 
                       help='Use Selenium for advanced scraping')
    parser.add_argument('--once', action='store_true', 
                       help='Run once instead of continuous monitoring')
    
    args = parser.parse_args()
    
    if args.mode == 'test':
        print("Running scraper tests...")
        from test_scraper import main as test_main
        success = test_main()
        sys.exit(0 if success else 1)
    
    elif args.mode == 'basic':
        print("Starting basic Chelsea FC ticket scraper...")
        from chelsea_ticket_scraper import ChelseaTicketScraper
        scraper = ChelseaTicketScraper()
        
        if args.once:
            print("Running single check...")
            scraper.run_check()
        else:
            print("Starting continuous monitoring...")
            scraper.start_monitoring()
    
    elif args.mode == 'advanced':
        print("Starting advanced Chelsea FC ticket scraper...")
        from advanced_scraper import AdvancedChelseaTicketScraper
        scraper = AdvancedChelseaTicketScraper(use_selenium=args.selenium)
        
        if args.once:
            print("Running single check...")
            scraper.run_check()
        else:
            print("Starting continuous monitoring...")
            scraper.start_monitoring()

if __name__ == "__main__":
    main()
