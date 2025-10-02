#!/usr/bin/env python3
"""
Setup script for Chelsea FC Ticket Scraper
"""

import subprocess
import sys
import os
import json

def install_requirements():
    """Install required packages"""
    print("Installing required packages...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("✓ Requirements installed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"✗ Error installing requirements: {e}")
        return False

def install_selenium():
    """Install Selenium for advanced scraping"""
    print("Installing Selenium for advanced scraping...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "selenium"])
        print("✓ Selenium installed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"✗ Error installing Selenium: {e}")
        return False

def setup_chromedriver():
    """Setup ChromeDriver for Selenium"""
    print("Setting up ChromeDriver...")
    try:
        # Try to install webdriver-manager
        subprocess.check_call([sys.executable, "-m", "pip", "install", "webdriver-manager"])
        
        # Create a test script to verify ChromeDriver setup
        test_script = """
from selenium import webdriver
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.chrome.service import Service

try:
    service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service)
    driver.get("https://www.google.com")
    print("✓ ChromeDriver setup successful")
    driver.quit()
except Exception as e:
    print(f"✗ ChromeDriver setup failed: {e}")
"""
        
        with open("test_chromedriver.py", "w") as f:
            f.write(test_script)
        
        result = subprocess.run([sys.executable, "test_chromedriver.py"], 
                              capture_output=True, text=True)
        
        if result.returncode == 0:
            print("✓ ChromeDriver setup successful")
            os.remove("test_chromedriver.py")
            return True
        else:
            print(f"✗ ChromeDriver setup failed: {result.stderr}")
            return False
            
    except Exception as e:
        print(f"✗ Error setting up ChromeDriver: {e}")
        return False

def create_config():
    """Create configuration file"""
    print("Creating configuration file...")
    
    config = {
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
    
    if not os.path.exists("config.json"):
        with open("config.json", "w") as f:
            json.dump(config, f, indent=2)
        print("✓ Configuration file created: config.json")
    else:
        print("✓ Configuration file already exists: config.json")
    
    return True

def create_sample_scripts():
    """Create sample scripts for different use cases"""
    
    # Basic scraper script
    basic_script = """#!/usr/bin/env python3
from chelsea_ticket_scraper import ChelseaTicketScraper

if __name__ == "__main__":
    scraper = ChelseaTicketScraper()
    scraper.start_monitoring()
"""
    
    with open("run_basic_scraper.py", "w") as f:
        f.write(basic_script)
    
    # Advanced scraper script
    advanced_script = """#!/usr/bin/env python3
from advanced_scraper import AdvancedChelseaTicketScraper

if __name__ == "__main__":
    scraper = AdvancedChelseaTicketScraper(use_selenium=True)
    scraper.start_monitoring()
"""
    
    with open("run_advanced_scraper.py", "w") as f:
        f.write(advanced_script)
    
    # One-time check script
    one_time_script = """#!/usr/bin/env python3
from chelsea_ticket_scraper import ChelseaTicketScraper

if __name__ == "__main__":
    scraper = ChelseaTicketScraper()
    scraper.run_check()  # Run once instead of continuous monitoring
"""
    
    with open("check_once.py", "w") as f:
        f.write(one_time_script)
    
    print("✓ Sample scripts created:")
    print("  - run_basic_scraper.py")
    print("  - run_advanced_scraper.py")
    print("  - check_once.py")

def main():
    """Main setup function"""
    print("Chelsea FC Ticket Scraper Setup")
    print("=" * 40)
    
    # Install basic requirements
    if not install_requirements():
        print("Setup failed at requirements installation")
        return False
    
    # Create configuration
    create_config()
    
    # Create sample scripts
    create_sample_scripts()
    
    # Ask about Selenium setup
    print("\nAdvanced Features Setup")
    print("-" * 20)
    response = input("Do you want to install Selenium for advanced scraping? (y/n): ").lower()
    
    if response in ['y', 'yes']:
        if install_selenium():
            setup_chromedriver()
        else:
            print("Selenium installation failed, but basic scraper will still work")
    
    print("\n" + "=" * 40)
    print("Setup Complete!")
    print("\nNext steps:")
    print("1. Edit config.json to configure notifications")
    print("2. Run: python run_basic_scraper.py")
    print("3. Or run: python check_once.py for a one-time check")
    print("\nFor advanced features with Selenium:")
    print("1. Make sure Chrome browser is installed")
    print("2. Run: python run_advanced_scraper.py")
    
    return True

if __name__ == "__main__":
    main()
