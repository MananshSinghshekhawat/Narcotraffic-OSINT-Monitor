import requests
import json

# Base URL for the Django server
BASE_URL = 'http://127.0.0.1:8000'

def login_user(email, password):
    """Login user and return JWT tokens"""
    url = f'{BASE_URL}/api/token/'
    data = {
        'email': email,
        'password': password
    }
    
    response = requests.post(url, json=data)
    if response.status_code == 200:
        return response.json()
    else:
        print(f"Login failed: {response.status_code}")
        print(response.text)
        return None

def get_accounts(auth_token):
    """Get all accounts with authentication"""
    url = f'{BASE_URL}/api/osint/accounts/'
    headers = {
        'Authorization': f'Bearer {auth_token}'
    }
    
    response = requests.get(url, headers=headers)
    return response

def create_case(auth_token, case_data):
    """Create a new case with authentication"""
    url = f'{BASE_URL}/api/osint/cases/create/'
    headers = {
        'Authorization': f'Bearer {auth_token}',
        'Content-Type': 'application/json'
    }
    
    response = requests.post(url, headers=headers, json=case_data)
    return response

def main():
    print("Narcotraffic OSINT Monitor API Example")
    print("=" * 50)
    
    # Example 1: Login as admin
    print("\n1. Logging in as admin user...")
    admin_login = login_user('admin@admin.com', 'adminpassword')  # Use the password you set during createsuperuser
    
    if admin_login:
        print(f"Admin login successful!")
        print(f"Access token: {admin_login.get('access', '')[:20]}...")
        
        # Example 2: Get accounts (this will require authentication)
        print("\n2. Getting accounts...")
        accounts_response = get_accounts(admin_login['access'])
        print(f"Response: {accounts_response.status_code}")
        
        if accounts_response.status_code == 200:
            accounts = accounts_response.json()
            print(f"Found {len(accounts)} accounts")
        else:
            print(f"Error: {accounts_response.text}")
    
    # Example 3: Login as analyst
    print("\n3. Logging in as analyst user...")
    analyst_login = login_user('analyst@example.com', 'password123')
    
    if analyst_login:
        print(f"Analyst login successful!")
        print(f"Access token: {analyst_login.get('access', '')[:20]}...")
        
        # Example 4: Get dashboard stats as analyst
        print("\n4. Getting dashboard stats as analyst...")
        stats_url = f'{BASE_URL}/api/osint/dashboard-stats/'
        headers = {
            'Authorization': f'Bearer {analyst_login["access"]}'
        }
        
        stats_response = requests.get(stats_url, headers=headers)
        print(f"Response: {stats_response.status_code}")
        
        if stats_response.status_code == 200:
            stats = stats_response.json()
            print("Dashboard stats:")
            for key, value in stats.items():
                print(f"  {key}: {value}")
        else:
            print(f"Error: {stats_response.text}")
    
    print("\nAPI example completed!")

if __name__ == "__main__":
    main()