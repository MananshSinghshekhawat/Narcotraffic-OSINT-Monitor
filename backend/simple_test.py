import requests
import json

# Base URL for the Django server
BASE_URL = 'http://127.0.0.1:8000'

def simple_test():
    print("Simple API test...")
    
    # Get JWT token
    print("\n1. Getting JWT token...")
    login_data = {
        'email': 'admin@test.com',
        'password': 'testpass123'
    }
    response = requests.post(f'{BASE_URL}/api/token/', json=login_data)
    
    if response.status_code == 200:
        token_data = response.json()
        access_token = token_data['access']
        print(f"✓ Token obtained successfully")
        
        # Set headers for authenticated requests
        headers = {
            'Authorization': f'Bearer {access_token}',
            'Content-Type': 'application/json'
        }
        
        # Test getting accounts
        print("\n2. Getting accounts...")
        response = requests.get(f'{BASE_URL}/api/osint/accounts/', headers=headers)
        print(f"Response status: {response.status_code}")
        
        if response.status_code == 200:
            accounts_data = response.json()
            print(f"Response type: {type(accounts_data)}")
            
            # Handle paginated response
            if 'results' in accounts_data:
                accounts = accounts_data['results']
                print(f"Found {len(accounts)} accounts in results")
                
                if len(accounts) > 0:
                    # Test updating risk score for the first account
                    account = accounts[0]
                    account_id = account['id']
                    print(f"\n3. Updating risk score for account {account['username']}...")
                    
                    risk_update_data = {
                        'risk_score': 99
                    }
                    response = requests.put(f'{BASE_URL}/api/osint/accounts/{account_id}/update-risk/', 
                                           json=risk_update_data, headers=headers)
                    print(f"Update response status: {response.status_code}")
                    
                    if response.status_code == 200:
                        updated_account = response.json()
                        print(f"✓ Risk score updated to {updated_account['risk_score']}")
            else:
                print("No results in response or unexpected format")
                print(f"Response content: {accounts_data}")
        
        # Test creating an alert (only if we have an account_id)
        print("\n4. Creating an alert...")
        if 'account_id' in locals():  # Only if we have an account_id from above
            alert_data = {
                'account': account_id,
                'title': 'Test Alert',
                'description': 'This is a test alert',
                'status': 'new'
            }
            response = requests.post(f'{BASE_URL}/api/osint/alerts/create/', 
                                   json=alert_data, headers=headers)
            print(f"Alert creation status: {response.status_code}")
            
            if response.status_code == 201:
                print("✓ Alert created successfully")
        else:
            print("Skipping alert creation - no account ID available")
        
        print("\n✓ Simple test completed!")
    else:
        print(f"✗ Failed to get token: {response.status_code}")
        print(response.text)

if __name__ == "__main__":
    simple_test()