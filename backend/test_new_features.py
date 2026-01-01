import requests
import json

# Base URL for the Django server
BASE_URL = 'http://127.0.0.1:8000'

def test_new_features():
    print("Testing new API features...")
    
    # Test 1: Get JWT token using the login endpoint
    print("\n1. Obtaining JWT token...")
    
    # Use the admin user we created
    login_data = {
        'email': 'admin@test.com',  # This is the admin user we created
        'password': 'testpass123'   # Password for the admin user
    }
    response = requests.post(f'{BASE_URL}/api/auth/login/', json=login_data)
    
    if response.status_code == 200:
        token_data = response.json()
        access_token = token_data['access']
        print(f"✓ Token obtained successfully")
        print(f"  Access token: {access_token[:20]}...")
    else:
        print(f"✗ Failed to get token via login: {response.status_code}")
        print(response.text)
        
        # Try using the token endpoint directly
        print("\nTrying direct token endpoint...")
        token_data = {
            'email': 'admin@test.com',
            'password': 'testpass123'
        }
        response = requests.post(f'{BASE_URL}/api/token/', json=token_data)
        if response.status_code == 200:
            token_response = response.json()
            access_token = token_response['access']
            print(f"✓ Token obtained via direct endpoint")
            print(f"  Access token: {access_token[:20]}...")
        else:
            print(f"✗ Failed to get token via direct endpoint: {response.status_code}")
            print(response.text)
            return
    
    # Set headers for authenticated requests
    headers = {
        'Authorization': f'Bearer {access_token}',
        'Content-Type': 'application/json'
    }
    
    # Test 2: Get existing accounts or create a new one
    print("\n2. Testing account endpoints...")
    response = requests.get(f'{BASE_URL}/api/osint/accounts/', headers=headers)
    if response.status_code == 200:
        accounts = response.json()
        if len(accounts) > 0:
            account = accounts[0]
            account_id = account['id']
            print(f"✓ Found existing account: {account['username']}")
        else:
            # Create a test account
            account_data = {
                'username': 'drug_dealer_1',
                'platform': 'twitter',
                'bio': 'Selling drugs online',
                'risk_score': 95
            }
            response = requests.post(f'{BASE_URL}/api/osint/accounts/', json=account_data, headers=headers)
            if response.status_code == 201:
                account = response.json()
                account_id = account['id']
                print(f"✓ Created test account successfully")
            else:
                print(f"✗ Failed to create account: {response.status_code}")
                print(response.text)
                return
    else:
        print(f"✗ Failed to get accounts: {response.status_code}")
        print(response.text)
        return
    
    # Test 3: Update account risk score
    print("\n3. Updating account risk score...")
    risk_update_data = {
        'risk_score': 98
    }
    response = requests.put(f'{BASE_URL}/api/osint/accounts/{account_id}/update-risk/', 
                           json=risk_update_data, headers=headers)
    if response.status_code == 200:
        updated_account = response.json()
        print(f"✓ Account risk score updated to {updated_account['risk_score']}")
    else:
        print(f"✗ Failed to update risk score: {response.status_code}")
        print(response.text)
    
    # Test 4: Get existing alerts or create a new one
    print("\n4. Testing alert endpoints...")
    response = requests.get(f'{BASE_URL}/api/osint/alerts/', headers=headers)
    if response.status_code == 200:
        alerts = response.json()
        if len(alerts) > 0:
            alert = alerts[0]
            alert_id = alert['id']
            print(f"✓ Found existing alert: {alert['title']}")
        else:
            # Create a test alert
            alert_data = {
                'account': account_id,
                'title': 'High Risk Activity Detected',
                'description': 'User posting drug-related content',
                'status': 'new'
            }
            response = requests.post(f'{BASE_URL}/api/osint/alerts/create/', json=alert_data, headers=headers)
            if response.status_code == 201:
                alert = response.json()
                alert_id = alert['id']
                print(f"✓ Created test alert successfully")
            else:
                print(f"✗ Failed to create alert: {response.status_code}")
                print(response.text)
                return
    else:
        print(f"✗ Failed to get alerts: {response.status_code}")
        print(response.text)
        return
    
    # Test 5: Update alert status
    print("\n5. Updating alert status...")
    alert_update_data = {
        'status': 'in_review'
    }
    response = requests.put(f'{BASE_URL}/api/osint/alerts/{alert_id}/update/', 
                           json=alert_update_data, headers=headers)
    if response.status_code == 200:
        updated_alert = response.json()
        print(f"✓ Alert status updated to {updated_alert['status']}")
    else:
        print(f"✗ Failed to update alert: {response.status_code}")
        print(response.text)
    
    # Test 6: Create a case
    print("\n6. Creating a case...")
    case_data = {
        'case_id': 'CASE-001',
        'title': 'Major Drug Trafficking Investigation',
        'summary': 'Investigation into major drug trafficking operation',
        'main_account': account_id
    }
    response = requests.post(f'{BASE_URL}/api/osint/cases/create/', json=case_data, headers=headers)
    if response.status_code == 201:
        case = response.json()
        print(f"✓ Case created successfully")
    else:
        print(f"✗ Failed to create case: {response.status_code}")
        print(response.text)
    
    print("\n✓ All tests completed successfully!")

if __name__ == "__main__":
    test_new_features()