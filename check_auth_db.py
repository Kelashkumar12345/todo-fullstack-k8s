import sqlite3
import os
import time

db_path = 'frontend/auth.db'
print(f"Checking auth database at: {db_path}")

if os.path.exists(db_path):
    print(f"✓ Database file exists (size: {os.path.getsize(db_path)} bytes)")
    
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Get tables
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
    tables = [row[0] for row in cursor.fetchall()]
    print(f"\nTables found: {tables}")
    
    # Check user table
    if 'user' in tables:
        cursor.execute('SELECT COUNT(*) FROM user')
        user_count = cursor.fetchone()[0]
        print(f"\n✓ User count: {user_count}")
        
        if user_count > 0:
            cursor.execute('SELECT id, email, createdAt FROM user LIMIT 5')
            for row in cursor.fetchall():
                print(f"  - ID: {row[0]}, Email: {row[1]}")
    
    # Check session table
    if 'session' in tables:
        cursor.execute('SELECT COUNT(*) FROM session')
        session_count = cursor.fetchone()[0]
        print(f"\n✓ Session count: {session_count}")
        
        if session_count > 0:
            cursor.execute('SELECT userId, token, expiresAt FROM session LIMIT 3')
            for row in cursor.fetchall():
                expires_at = row[2]
                print(f"  - User: {row[0]}, Token: {row[1][:20]}..., Expires: {expires_at}")
    
    # Check account table
    if 'account' in tables:
        cursor.execute('SELECT COUNT(*) FROM account')
        account_count = cursor.fetchone()[0]
        print(f"\n✓ Account count: {account_count}")
    
    conn.close()
    print("\n✓ Database is accessible")
else:
    print(f"✗ Database file not found at {db_path}")
