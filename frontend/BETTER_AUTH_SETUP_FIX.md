# Better Auth Setup Fix

## Problem Identified

The Better Auth setup was failing with a 500 error because the database schema was missing the required `token` column in the `session` table. The manual database setup script was incomplete.

## Root Cause

1. The `session` table was missing the `token TEXT NOT NULL UNIQUE` column
2. The database was locked by the running Next.js dev server, preventing schema updates

## Solution

Follow these steps to fix the Better Auth setup:

### Step 1: Stop the Next.js Development Server

**IMPORTANT**: You MUST stop the running Next.js dev server first. The database file is locked while the server is running.

Press `Ctrl+C` in the terminal where `npm run dev` is running.

### Step 2: Recreate the Database with Correct Schema

Run the updated setup script:

```bash
cd frontend
npm run setup-auth
```

This will:
- Delete the existing `auth.db` file
- Create a fresh database with the correct schema
- Add the `token` column to the `session` table with UNIQUE constraint
- Create all required tables: `user`, `session`, `account`, `verification`
- Add performance indexes

### Step 3: Restart the Next.js Development Server

```bash
npm run dev
```

### Step 4: Test the Sign-Up Endpoint

```bash
curl -X POST http://localhost:3000/api/auth/sign-up/email \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com","password":"Test123456","name":"Test User"}'
```

Expected response:
```json
{
  "user": {
    "id": "...",
    "email": "test@example.com",
    "name": "Test User",
    "emailVerified": false
  },
  "session": {
    "id": "...",
    "userId": "...",
    "expiresAt": ...
  }
}
```

## Files Modified

### D:\todo-fullstack\frontend\lib\auth.ts
- Updated to use Better Auth's recommended configuration pattern
- Added `nextCookies()` plugin for proper cookie handling
- Using absolute path for SQLite database

### D:\todo-fullstack\frontend\scripts\setup-auth-db.ts
- Fixed to include the `token` column in the `session` table
- Added UNIQUE constraint on the token column
- Improved to delete existing database before creating new one
- Added better logging

### D:\todo-fullstack\frontend\package.json
- Added `tsx` dev dependency for running TypeScript scripts
- Added `setup-auth` script command

## Database Schema

The complete Better Auth schema for SQLite:

### user table
- id: TEXT PRIMARY KEY
- email: TEXT NOT NULL UNIQUE
- emailVerified: INTEGER NOT NULL DEFAULT 0
- name: TEXT
- createdAt: INTEGER NOT NULL
- updatedAt: INTEGER NOT NULL
- image: TEXT

### session table
- id: TEXT PRIMARY KEY
- userId: TEXT NOT NULL
- **token: TEXT NOT NULL UNIQUE** ← This was missing!
- expiresAt: INTEGER NOT NULL
- ipAddress: TEXT
- userAgent: TEXT
- createdAt: INTEGER NOT NULL
- updatedAt: INTEGER NOT NULL

### account table
- id: TEXT PRIMARY KEY
- userId: TEXT NOT NULL
- accountId: TEXT NOT NULL
- providerId: TEXT NOT NULL
- accessToken: TEXT
- refreshToken: TEXT
- idToken: TEXT
- expiresAt: INTEGER
- password: TEXT
- createdAt: INTEGER NOT NULL
- updatedAt: INTEGER NOT NULL

### verification table
- id: TEXT PRIMARY KEY
- identifier: TEXT NOT NULL
- value: TEXT NOT NULL
- expiresAt: INTEGER NOT NULL
- createdAt: INTEGER NOT NULL
- updatedAt: INTEGER NOT NULL

## Environment Variables

Ensure D:\todo-fullstack\frontend\.env.local contains:

```env
BETTER_AUTH_SECRET=1RtjgYz5V0YGDkLZWRSGgv1Kk9CZVeQD
NEXT_PUBLIC_AUTH_URL=http://localhost:3000/api/auth
NEXT_PUBLIC_API_URL=http://localhost:8000
```

## Reference Documentation

- [Better Auth SQLite Adapter](https://www.better-auth.com/docs/adapters/sqlite)
- [Better Auth Next.js Integration](https://www.better-auth.com/docs/integrations/next)
- [Better Auth Database Concepts](https://www.better-auth.com/docs/concepts/database)
