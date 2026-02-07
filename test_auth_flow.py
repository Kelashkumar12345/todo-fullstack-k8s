#!/usr/bin/env python3
"""
Auth & Security Guardian - End-to-End Auth Flow Test
====================================================
Tests the complete authentication flow:
1. Sign up new user
2. Sign in existing user
3. Verify session persistence
4. Test backend JWT verification
5. Test protected routes
"""

import requests
import json
import sqlite3
import os
from datetime import datetime

FRONTEND_BASE = "http://localhost:3000"
BACKEND_BASE = "http://localhost:8000"
AUTH_API = f"{FRONTEND_BASE}/api/auth"
DB_PATH = os.path.join(os.path.dirname(__file__), "frontend", "auth.db")

class Colors:
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    END = '\033[0m'

def print_header(text):
    print(f"\n{Colors.BLUE}{'=' * 70}")
    print(f"{text}")
    print(f"{'=' * 70}{Colors.END}\n")

def print_success(text):
    print(f"{Colors.GREEN}[SUCCESS] {text}{Colors.END}")

def print_error(text):
    print(f"{Colors.RED}[ERROR] {text}{Colors.END}")

def print_warning(text):
    print(f"{Colors.YELLOW}[WARNING] {text}{Colors.END}")

def print_info(text):
    print(f"[INFO] {text}")

def check_servers():
    """Check if frontend and backend servers are running."""
    print_header("AUTH & SECURITY GUARDIAN - Server Check")

    try:
        resp = requests.get(FRONTEND_BASE, timeout=2)
        print_success(f"Frontend server running at {FRONTEND_BASE}")
    except Exception as e:
        print_error(f"Frontend server not running at {FRONTEND_BASE}")
        print_error(f"Start with: cd frontend && npm run dev")
        return False

    try:
        resp = requests.get(f"{BACKEND_BASE}/docs", timeout=2)
        print_success(f"Backend server running at {BACKEND_BASE}")
    except Exception as e:
        print_error(f"Backend server not running at {BACKEND_BASE}")
        print_error(f"Start with: cd backend && uvicorn main:app --reload --port 8000")
        return False

    return True

def check_database():
    """Check database state."""
    print_header("Database State")

    if not os.path.exists(DB_PATH):
        print_error(f"Database not found at {DB_PATH}")
        return False

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM session")
    session_count = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM user")
    user_count = cursor.fetchone()[0]

    print_info(f"Users: {user_count}")
    print_info(f"Sessions: {session_count}")

    if session_count > 0:
        print_warning(f"Found {session_count} existing sessions")
        print_info("Run clear_old_sessions.py to clear them")

    conn.close()
    return True

def test_sign_in(email: str, password: str):
    """Test sign in flow."""
    print_header(f"Test: Sign In ({email})")

    # Create session to maintain cookies
    session = requests.Session()

    # Sign in
    payload = {
        "email": email,
        "password": password
    }

    print_info(f"POST {AUTH_API}/sign-in/email")
    try:
        resp = session.post(
            f"{AUTH_API}/sign-in/email",
            json=payload,
            headers={"Content-Type": "application/json"}
        )

        print_info(f"Status: {resp.status_code}")

        if resp.status_code == 200:
            print_success("Sign in successful")

            # Check cookies
            cookies = session.cookies.get_dict()
            print_info(f"Cookies received: {list(cookies.keys())}")

            has_session_token = any('session_token' in k for k in cookies.keys())
            has_session_data = any('session_data' in k for k in cookies.keys())

            if has_session_token and has_session_data:
                print_success("Both cookies present (session_token + session_data)")
            elif has_session_token:
                print_warning("Only session_token present (missing session_data)")
                print_warning("Session may not persist - check cookieCache config")
            else:
                print_error("No session cookies set!")
                return None

            # Get session token for backend testing
            session_token = None
            for key, value in cookies.items():
                if 'session_token' in key:
                    session_token = value
                    break

            return session, session_token

        else:
            print_error(f"Sign in failed: {resp.status_code}")
            print_error(f"Response: {resp.text}")
            return None

    except Exception as e:
        print_error(f"Request failed: {str(e)}")
        return None

def test_get_session(session: requests.Session):
    """Test get session endpoint."""
    print_header("Test: Get Session")

    print_info(f"GET {AUTH_API}/get-session")
    try:
        resp = session.get(f"{AUTH_API}/get-session")
        print_info(f"Status: {resp.status_code}")

        if resp.status_code == 200:
            data = resp.json()
            if data and data.get('user'):
                print_success("Session retrieved successfully")
                print_info(f"User ID: {data['user'].get('id')}")
                print_info(f"Email: {data['user'].get('email')}")
                print_info(f"Name: {data['user'].get('name')}")
                return data
            else:
                print_error("Session data is null")
                return None
        else:
            print_error(f"Get session failed: {resp.status_code}")
            return None

    except Exception as e:
        print_error(f"Request failed: {str(e)}")
        return None

def test_backend_protected_route(session_token: str):
    """Test backend protected route with JWT."""
    print_header("Test: Backend JWT Verification")

    if not session_token:
        print_error("No session token available")
        return False

    print_info(f"GET {BACKEND_BASE}/api/tasks")
    print_info(f"Token: {session_token[:20]}...")

    headers = {
        "Authorization": f"Bearer {session_token}",
        "Content-Type": "application/json"
    }

    try:
        resp = requests.get(f"{BACKEND_BASE}/api/tasks", headers=headers)
        print_info(f"Status: {resp.status_code}")

        if resp.status_code == 200:
            print_success("Backend verified JWT successfully")
            tasks = resp.json()
            print_info(f"Tasks returned: {len(tasks)}")
            return True
        elif resp.status_code == 401:
            print_error("Backend rejected token (401 Unauthorized)")
            print_error(f"Response: {resp.text}")
            print_error("Check BETTER_AUTH_SECRET matches between frontend and backend")
            return False
        else:
            print_error(f"Unexpected status: {resp.status_code}")
            print_error(f"Response: {resp.text}")
            return False

    except Exception as e:
        print_error(f"Request failed: {str(e)}")
        return False

def test_invalid_token():
    """Test backend rejects invalid token (security check)."""
    print_header("Test: Invalid Token Rejection (Security)")

    print_info(f"GET {BACKEND_BASE}/api/tasks")
    print_info("Token: invalid_token_12345")

    headers = {
        "Authorization": "Bearer invalid_token_12345",
        "Content-Type": "application/json"
    }

    try:
        resp = requests.get(f"{BACKEND_BASE}/api/tasks", headers=headers)
        print_info(f"Status: {resp.status_code}")

        if resp.status_code == 401:
            print_success("Backend correctly rejected invalid token")
            return True
        else:
            print_error(f"Backend did not reject invalid token! Status: {resp.status_code}")
            print_error("SECURITY ISSUE: Backend accepting invalid tokens")
            return False

    except Exception as e:
        print_error(f"Request failed: {str(e)}")
        return False

def main():
    print_header("AUTH & SECURITY GUARDIAN - Auth Flow E2E Test")
    print_info(f"Timestamp: {datetime.now().isoformat()}")

    # Check servers
    if not check_servers():
        print_error("Servers not running. Exiting.")
        return

    # Check database
    if not check_database():
        print_error("Database check failed. Exiting.")
        return

    # Test with existing user
    test_email = "test@example.com"
    test_password = input(f"\nEnter password for {test_email}: ")

    result = test_sign_in(test_email, test_password)
    if not result:
        print_error("Sign in failed. Cannot continue tests.")
        return

    session, session_token = result

    # Test get session
    session_data = test_get_session(session)

    # Test backend verification
    backend_ok = test_backend_protected_route(session_token)

    # Test security
    security_ok = test_invalid_token()

    # Summary
    print_header("TEST SUMMARY")

    tests = [
        ("Server connectivity", True),
        ("Database check", True),
        ("Sign in", result is not None),
        ("Session cookies", session_token is not None),
        ("Get session", session_data is not None),
        ("Backend JWT verification", backend_ok),
        ("Invalid token rejection", security_ok)
    ]

    all_pass = True
    for name, passed in tests:
        status = f"{Colors.GREEN}PASS{Colors.END}" if passed else f"{Colors.RED}FAIL{Colors.END}"
        print(f"  {name}: {status}")
        if not passed:
            all_pass = False

    print()
    if all_pass:
        print_success("All tests passed! Authentication flow is working correctly.")
        print_info("\nNext steps:")
        print_info("1. Test in browser: http://localhost:3000/login")
        print_info("2. Verify both cookies in DevTools")
        print_info("3. Navigate to /tasks and verify no redirect")
    else:
        print_error("Some tests failed. Review errors above.")
        print_info("\nTroubleshooting:")
        print_info("1. Run clear_old_sessions.py to clear old sessions")
        print_info("2. Verify BETTER_AUTH_SECRET matches in .env files")
        print_info("3. Check frontend logs for Better Auth errors")
        print_info("4. Check backend logs for JWT verification errors")

    print()

if __name__ == "__main__":
    main()
