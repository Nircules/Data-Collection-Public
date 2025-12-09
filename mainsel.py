import requests
import creds

base_api_url = "http://localhost:8000"
api_url = f"{base_api_url}/orders/"
# Standard DRF token auth endpoint
login_api_url = f"{base_api_url}/accounts/token/"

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

# Use the base_api_url from the top of the file
api_url = f"{base_api_url}/orders/"
all_orders_response = requests.get(api_url, headers=headers)

if all_orders_response.status_code == 200:
    all_orders = all_orders_response.json()
    for order in all_orders:
        if order.get('pickup_branch') == 7 and order.get('order_date', '').startswith('2025-11'):
            # Update the is_paid field
            order['is_paid'] = True
            # Send the complete order object for PUT request
            update_response = requests.put(
                f"{api_url}{order['id']}", json=order, headers=headers)
            if update_response.status_code not in [200, 204]:
                print(
                    f"Failed to update order {order['id']}: {update_response.status_code} - {update_response.text}")
            else:
                print(
                    f"Successfully updated order {order['id']}: is_paid = True")

else:
    print("Failed to retrieve orders")
