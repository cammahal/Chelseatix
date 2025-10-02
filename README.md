# Chelsea FC Ticket Scraper

A comprehensive web scraper for monitoring Chelsea FC's ticket on-sale dates across all membership tiers. This tool continuously monitors the [Chelsea FC On Sale Dates page](https://www.chelseafc.com/en/all-on-sale-dates-men) and notifies you when new fixtures and ticket sales are added.

## Features

- **Continuous Monitoring**: Automatically checks for new ticket sales at configurable intervals
- **Multiple Scraping Methods**: Basic requests-based scraping and advanced Selenium-based scraping for dynamic content
- **Smart Data Extraction**: Uses multiple strategies to extract ticket information from various page structures
- **Notification System**: Email and webhook notifications for new ticket sales
- **Data Persistence**: Stores ticket data locally and detects changes
- **Configurable**: Easy configuration through JSON file

## Installation

### Quick Setup

1. **Run the setup script**:
   ```bash
   python setup.py
   ```

2. **Or install manually**:
   ```bash
   pip install -r requirements.txt
   ```

### Advanced Setup (with Selenium)

For better handling of dynamic content:

```bash
pip install selenium webdriver-manager
```

Make sure you have Chrome browser installed on your system.

## Usage

### Basic Scraper

```bash
python run_basic_scraper.py
```

### Advanced Scraper (with Selenium)

```bash
python run_advanced_scraper.py
```

### One-time Check

```bash
python check_once.py
```

### Direct Usage

```python
from chelsea_ticket_scraper import ChelseaTicketScraper

# Create scraper instance
scraper = ChelseaTicketScraper()

# Run a single check
scraper.run_check()

# Or start continuous monitoring
scraper.start_monitoring()
```

## Configuration

Edit `config.json` to customize the scraper:

```json
{
  "check_interval_minutes": 30,
  "use_selenium": false,
  "selenium_wait_timeout": 10,
  "email_notifications": {
    "enabled": true,
    "smtp_server": "smtp.gmail.com",
    "smtp_port": 587,
    "sender_email": "your_email@gmail.com",
    "sender_password": "your_app_password",
    "recipient_emails": ["recipient@example.com"]
  },
  "webhook_notifications": {
    "enabled": true,
    "webhook_url": "https://your-webhook-url.com/endpoint"
  }
}
```

### Configuration Options

- **check_interval_minutes**: How often to check for new ticket sales (default: 30 minutes)
- **use_selenium**: Enable Selenium for dynamic content (requires Chrome)
- **selenium_wait_timeout**: Timeout for Selenium page loads (default: 10 seconds)
- **email_notifications**: Configure email alerts
- **webhook_notifications**: Configure webhook notifications

## Email Notifications

To enable email notifications:

1. **Gmail Setup**:
   - Enable 2-factor authentication
   - Generate an app password
   - Use your Gmail address and app password in config

2. **Other Email Providers**:
   - Update `smtp_server` and `smtp_port` in config
   - Use appropriate credentials

## Webhook Notifications

The scraper can send JSON payloads to webhook URLs when new ticket sales are detected:

```json
{
  "timestamp": "2024-01-15T10:30:00",
  "new_entries_count": 2,
  "entries": [
    {
      "fixture": "Chelsea vs Arsenal",
      "date": "2024-02-15",
      "time": "15:00",
      "venue": "Stamford Bridge",
      "membership_tier": "Season Ticket Holders",
      "sale_date": "2024-01-20",
      "sale_time": "09:00",
      "price_range": "£30-£80",
      "availability": "Available",
      "hash_id": "abc123..."
    }
  ]
}
```

## Data Storage

The scraper stores ticket data in `ticket_data.json` and logs activity in:
- `chelsea_scraper.log` (basic scraper)
- `chelsea_advanced_scraper.log` (advanced scraper)

## Troubleshooting

### Common Issues

1. **No data extracted**: The page structure may have changed. Try the advanced scraper with Selenium.

2. **Selenium errors**: Make sure Chrome browser is installed and up to date.

3. **Email not working**: Check your email credentials and app password settings.

4. **Rate limiting**: Increase the check interval in config.json.

### Debug Mode

Enable debug logging by modifying the logging level in the scraper files:

```python
logging.basicConfig(level=logging.DEBUG)
```

## Legal Considerations

- **Respect robots.txt**: Check Chelsea FC's robots.txt file
- **Rate limiting**: Don't overload their servers with too frequent requests
- **Terms of service**: Ensure compliance with Chelsea FC's website terms
- **Personal use**: This tool is intended for personal use only

## Contributing

Feel free to submit issues and enhancement requests!

## License

This project is for educational and personal use only. Please respect Chelsea FC's terms of service and website policies.
