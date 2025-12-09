# Data Collection Tool - WooCommerce to Django Scraper

A Python-based web scraper that automates the collection of order data from WooCommerce and syncs it to a Django REST API.

## 🚀 Features

-   **Web Scraping**: Automated data extraction from WooCommerce admin panel
-   **API Integration**: Syncs scraped data to Django REST API
-   **Selenium Automation**: Handles JavaScript-heavy pages
-   **JWT Authentication**: Secure API communication
-   **Order Tracking**: Prevents duplicate entries
-   **Branch Mapping**: Maps orders to specific business branches

## 🛠️ Tech Stack

-   **Python 3.8+**
-   **Selenium WebDriver** - Web automation
-   **BeautifulSoup4** - HTML parsing
-   **Requests** - HTTP client
-   **Chrome WebDriver** - Browser automation

## 📋 Prerequisites

-   Python 3.8 or higher
-   Chrome browser installed
-   ChromeDriver (compatible with your Chrome version)
-   Access to a WooCommerce admin panel
-   Django backend API (see Rafi-Tracky project)

## 🔧 Installation & Setup

1. Clone the repository and navigate to the project:

```bash
cd Data-Collection-Public
```

2. Create a virtual environment:

```bash
python -m venv myenv
source myenv/bin/activate  # On Windows: myenv\Scripts\activate
```

3. Install dependencies:

```bash
pip install -r requirements.txt
```

4. Install ChromeDriver:

-   Download from: https://chromedriver.chromium.org/
-   Make sure it matches your Chrome version
-   Add to PATH or place in project directory

5. Configure credentials:

```bash
cp creds.py.example creds.py
```

Edit `creds.py` with your actual credentials:

```python
# WooCommerce/Website credentials
username = "your_woocommerce_username"
password = "your_woocommerce_password"

# Django API credentials
api_username = "your_api_username"
api_password = "your_api_password"
```

6. Update API URLs:
   Edit `load_orders.py` and `mainsel.py` to point to your Django backend:

```python
base_api_url = "http://your-backend-url.com"
login_url = 'https://your-woocommerce-site.com/wp-admin'
order_url = 'https://your-woocommerce-site.com/wp-admin/edit.php?post_type=shop_order'
```

## 🎯 Usage

### Running the Scraper

```bash
python load_orders.py
```

The script will:

1. Authenticate with your Django API
2. Log in to WooCommerce admin
3. Scrape order data from the orders page
4. Send new orders to the Django API
5. Skip orders that already exist in the database

### Main Scripts

-   **load_orders.py** - Main scraper script with full functionality
-   **mainsel.py** - Alternative/simplified version
-   **classes.py** - Data models for Order objects

## 📂 Project Structure

```
Data-Collection-Public/
├── load_orders.py      # Main scraper script
├── mainsel.py          # Alternative scraper
├── classes.py          # Order class definition
├── creds.py.example    # Credentials template
├── requirements.txt    # Python dependencies
└── .gitignore          # Git ignore rules
```

## 🔍 How It Works

1. **Authentication**:

    - Logs into Django API to get JWT token
    - Uses Selenium to authenticate with WooCommerce

2. **Data Collection**:

    - Navigates to WooCommerce orders page
    - Parses HTML to extract order information
    - Maps branch names to branch IDs

3. **API Sync**:
    - Checks existing orders in Django database
    - Only sends new orders to avoid duplicates
    - Uses JWT bearer token for authentication

## ⚙️ Configuration

### Branch Mapping

Edit the `branches` dictionary in `load_orders.py` to match your business branches:

```python
branches = {
    "Branch Name 1": 0,
    "Branch Name 2": 1,
    "Branch Name 3": 2,
    # Add your branches here
}
```

### Selenium Options

Modify Chrome options in the script as needed:

```python
driver = webdriver.Chrome()  # Or add options for headless mode
```

## 🔒 Security Best Practices

-   **NEVER commit `creds.py`** - It's in .gitignore for a reason!
-   Use environment variables for production
-   Rotate credentials regularly
-   Use HTTPS for all API communications
-   Implement rate limiting on your API
-   Consider using API keys instead of username/password

## 🐛 Troubleshooting

### Common Issues

1. **ChromeDriver version mismatch**:

    - Download ChromeDriver matching your Chrome version
    - Check: `chrome://version/`

2. **Login failures**:

    - Verify credentials in `creds.py`
    - Check if website has changed login flow
    - Look for CAPTCHA or 2FA blocking automation

3. **Element not found errors**:

    - Website structure may have changed
    - Update selectors in the script
    - Add wait conditions for dynamic content

4. **API authentication errors**:
    - Verify Django backend is running
    - Check API endpoint URLs
    - Ensure JWT token is valid

## 📊 Dependencies

```
selenium>=4.0.0
beautifulsoup4>=4.9.0
requests>=2.25.0
```

## 🚀 Deployment

For production/scheduled runs:

1. Use environment variables instead of `creds.py`
2. Run in headless mode (faster, no GUI):

```python
from selenium.webdriver.chrome.options import Options
options = Options()
options.add_argument('--headless')
driver = webdriver.Chrome(options=options)
```

3. Set up as a scheduled task (cron job/Task Scheduler)
4. Add logging for monitoring
5. Implement error notifications

## 📝 License

This project is for educational and portfolio purposes.

## ⚠️ Disclaimer

This tool is for authorized use only. Make sure you have permission to scrape data from the target website. Respect robots.txt and terms of service.

## 👤 Author

Created to demonstrate web scraping, automation, and API integration skills.

## 🤝 Contributing

This is a portfolio project. Feedback welcome!
