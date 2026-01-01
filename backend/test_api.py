import requests
import json

# Base URL for the Django server
BASE_URL = 'http://127.0.0.1:8000'

def test_api_endpoints():
    print("Testing API endpoints...")
    
    # Test 1: Check if server is running
    try:
        response = requests.get(f'{BASE_URL}/api/osint/dashboard-stats/')
        print(f"Dashboard stats endpoint: {response.status_code}")
    except requests.exceptions.ConnectionError:
        print("Could not connect to server. Is it running?")
        return
    
    # Test 2: Try to get accounts (should require authentication)
    try:
        response = requests.get(f'{BASE_URL}/api/osint/accounts/')
        print(f"Accounts endpoint (no auth): {response.status_code}")
    except requests.exceptions.RequestException as e:
        print(f"Error testing accounts endpoint: {e}")
    
    # Test 3: Try to get token endpoint (should be accessible)
    try:
        response = requests.get(f'{BASE_URL}/api/token/')
        print(f"Token endpoint (GET): {response.status_code}")
    except requests.exceptions.RequestException as e:
        print(f"Error testing token endpoint: {e}")
    
    # Test 4: Try to access admin panel
    try:
        response = requests.get(f'{BASE_URL}/admin/')
        print(f"Admin panel: {response.status_code}")
    except requests.exceptions.RequestException as e:
        print(f"Error accessing admin panel: {e}")
    
    print("API endpoint testing complete.")

if __name__ == "__main__":
    test_api_endpoints()