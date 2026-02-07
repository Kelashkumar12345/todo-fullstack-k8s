# Test the authentication endpoints
import requests

# Test the auth session endpoint
try:
    response = requests.get('http://localhost:3001/api/auth/get-session', timeout=5)
    print(f"Auth endpoint status: {response.status_code}")
    print(f"Response: {response.text[:200]}...")
except Exception as e:
    print(f"Error connecting to auth endpoint: {e}")

# Test the login page
try:
    response = requests.get('http://localhost:3001/login', timeout=5)
    print(f"Login page status: {response.status_code}")
except Exception as e:
    print(f"Error connecting to login page: {e}")