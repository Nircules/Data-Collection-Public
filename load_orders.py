import requests
from datetime import date, datetime
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from bs4 import BeautifulSoup
import creds
from classes import Order

branches = {
    "הזמנות דחופות": 0,
    "מרכז BIG אילת": 1,
    "דיסק קלאב מקבוצת פטקום": 2,
    "אייס מול": 3,
    "מתחם RED": 4,
    "טיילת בית הגשר": 5,
    "משלוח בית לקוח": 7,
    "מחסן ראשי": 8,
}

# Django API endpoint
base_api_url = "http://localhost:8000"
api_url = f"{base_api_url}/orders/"
# Standard DRF token auth endpoint
login_api_url = f"{base_api_url}/accounts/token/"

# URLs for the website you want to scrape
login_url = 'https://your-woocommerce-site.com/wp-admin'
order_url = 'https://your-woocommerce-site.com/wp-admin/edit.php?post_type=shop_order&paged=1'

# Get authentication token from Django API
print("Authenticating with Django API...")
try:
    auth_response = requests.post(login_api_url, json={
        'username': creds.api_username,
        'password': creds.api_password
    })

    if auth_response.status_code == 200:
        response_data = auth_response.json()

        # Try different possible token keys
        token = response_data.get('token') or response_data.get(
            'access') or response_data.get('key')

        if token:
            print(
                f"Authentication successful! Token obtained.")
        else:
            print(
                f"ERROR: No token found in response. Response keys: {response_data.keys()}")
            exit(1)
    else:
        print(
            f"Authentication failed: {auth_response.status_code} - {auth_response.text}")
        exit(1)
except Exception as e:
    print(f"Error during authentication: {e}")
    import traceback
    traceback.print_exc()
    exit(1)

# Set up authentication headers for Django API
headers = {
    'Authorization': f'Bearer {token}',  # Changed from 'Token' to 'Bearer'
    'Content-Type': 'application/json'
}

# Fetch existing orders from the Django server
print("Fetching existing orders...")
all_orders_response = requests.get(api_url, headers=headers)

# Use a set for quick lookups
all_orders = {order['order_number'] for order in all_orders_response.json()}

# Set up the WebDriver
driver = webdriver.Chrome()  # Or use webdriver.Firefox() if you prefer Firefox
driver.get(login_url)
WebDriverWait(driver, 10).until(
    EC.presence_of_element_located((By.NAME, 'log'))
)

# Log in
username_input = driver.find_element(By.NAME, 'log')
password_input = driver.find_element(By.NAME, 'pwd')

username_input.send_keys(creds.username)
password_input.send_keys(creds.password)
password_input.send_keys(Keys.RETURN)  # Simulate pressing Enter

# Navigate to the order page
WebDriverWait(driver, 10).until(
    EC.presence_of_element_located(
        (By.CSS_SELECTOR, '#dashboard-widgets-wrap'))
)
driver.get(order_url)

# ******************** Start the magic HERE ********************
new_orders = []

while True:
    # Parse the current page
    soup = BeautifulSoup(driver.page_source, 'html.parser')
    order_links = soup.find_all(
        'a', class_='order-view')  # Extract order links

    for order_link in order_links:
        # Extract order number and customer name
        strong_text = order_link.find('strong').get_text(strip=True)
        order_number, customer_name = strong_text.split(' ', 1)
        order_number = order_number.lstrip('#')

        # Find the status element near the order link
        status_element = order_link.find_next('mark', class_='order-status')
        order_status = status_element.get_text(
            strip=True) if status_element else 'Unknown'

        # Skip already processed orders
        if order_number in all_orders or order_status in ('ממתין לתשלום', 'נכשל', 'בוטלו', 'בוטל'):
            print(f"Skipping order {order_number}")
            continue

        # Locate the same link using Selenium and click it
        try:
            selenium_order_link = driver.find_element(
                By.XPATH, f"//a[@href='{order_link['href']}']")
            WebDriverWait(driver, 10).until(EC.element_to_be_clickable(
                (By.XPATH, f"//a[@href='{order_link['href']}']")))
            selenium_order_link.click()
        except Exception as e:
            print(f"Error clicking the link for order {order_number}: {e}")
            continue

        # Wait for the order details page to load
        WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, 'div#poststuff'))
        )

        # Parse the order details page and process the order
        page_source = driver.page_source
        soup = BeautifulSoup(page_source, 'html.parser')

        # Extract order details here (e.g., email, phone, price, etc.)
        page_source = driver.page_source
        soup = BeautifulSoup(page_source, 'html.parser')

        order = Order.new_order()
        order.order_number = order_number
        order.customer_name = customer_name

        # Extract customer email
        email_element = soup.find(
            'a', href=lambda x: x and x.startswith('mailto:'))
        order.customer_email = email_element.get_text(
            strip=True) if email_element else 'Not found'

        # Extract customer phone
        phone_element = soup.find(
            'a', href=lambda x: x and x.startswith('tel:'))
        order.customer_phone = phone_element.get_text(
            strip=True) if phone_element else 'Not found'

        # Extract pickup branch
        pickup_branch = 'מחסן ראשי'
        pickup_branch_element = soup.find_all('p')
        for p in pickup_branch_element:
            if 'איסוף מסניף:' in p.get_text():
                pickup_branch = p.get_text(strip=True).split(':')[-1].strip()
                break
        order.pickup_branch = branches.get(pickup_branch, -1)

        # Extract pickup date
        pickup_date = 'Not found'
        pickup_date_element = soup.find_all('p')
        for p in pickup_date_element:
            if 'בחר תאריך איסוף:' in p.get_text():
                pickup_date = p.get_text(strip=True).split(':')[-1].strip()
                break
        order.pickup_date = pickup_date

        # Extract product description
        first_product_row = soup.select_one('tbody#order_line_items tr.item')
        if first_product_row:
            product_name_element = first_product_row.select_one(
                'td.name a.wc-order-item-name')
            product_name = product_name_element.get_text(
                strip=True) if product_name_element else 'Not found'
        else:
            product_name = 'Not found'
        order.description = product_name

        # Extract total price
        # Find the <td> containing the label "סה"כ הזמנה:"
        label_td = soup.find(
            'td', string=lambda text: text and 'סה"כ הזמנה:' in text)

        # Navigate to the parent <tr> and find the <td class="total">
        if label_td:
            total_row = label_td.find_parent(
                'tr')  # Move up to the parent <tr>
            total_td = total_row.find(
                'td', class_='total') if total_row else None

            # Extract the price from the <span> inside <td class="total">
            if total_td:
                price_element = total_td.find(
                    'span', class_='woocommerce-Price-amount amount')
                price = price_element.get_text(strip=True).replace('₪', '').replace(
                    ',', '').strip() if price_element else 'Not found'
            else:
                price = '0'
        else:
            price = '0'

        # Assign the cleaned price to order.total_price
        order.total_price = price

        # Assign the cleaned price to order.total_price
        order.total_price = price

        today = date.today().strftime('%Y-%m-%d')
        if order.pickup_date == 'לא רלוונטי':
            order.pickup_date = today
        else:
            order.pickup_date = datetime.strptime(
                order.pickup_date, "%d-%m-%Y").strftime("%Y-%m-%d")

        if pickup_branch == 'לא רלוונטי' or order_status.__contains__('הזמנה עברה למרכז'):
            order.pickup_branch = 7

        is_ready_for_pickup = (
            order_status == 'המוצר ממתין בסניף' or order_status.__contains__('הזמנה עברה למרכז'))

        # Add the order data to your processing logic
        order_data = {
            "user": 1,
            "order_number": order.order_number,
            "customer_name": order.customer_name,
            "customer_email": order.customer_email,
            "customer_phone": order.customer_phone,
            "pickup_branch": order.pickup_branch,
            "pickup_date": order.pickup_date,
            "description": order.description,
            "total_price": int(order.total_price.replace(",", "")),
            "transfer_branch": 1,
            "is_paid": False,
            "transfer": False,
            "is_transferred": False,
            "is_ready_for_pickup": is_ready_for_pickup,
            "order_date": today,
        }

        # Store the order data for later posting
        new_orders.append(order_data)

        # Return to the orders list page
        driver.back()
        WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.CLASS_NAME, 'order-view'))
        )

    # Check if there's a next page
    next_page = soup.select_one('a.next.page-numbers')
    if not next_page:
        break  # Exit the loop if no next page
    driver.get(next_page['href'])


print(new_orders)

# POST new orders to the Django server
for order_data in new_orders:
    response = requests.post(api_url, json=order_data, headers=headers)
    if response.status_code in (200, 201):
        print(f"Order {order_data['order_number']} posted successfully!")
    else:
        print(
            f"Failed to post order {order_data['order_number']}. Status code: {response.status_code}, Response: {response.text}")

# Close the browser
driver.quit()
