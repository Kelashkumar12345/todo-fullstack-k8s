#!/usr/bin/env tsx
/**
 * Better Auth Database Setup Script
 *
 * This script initializes the SQLite database for Better Auth
 * Run this before starting the application for the first time
 *
 * Schema based on Better Auth v1.4.18 requirements
 */

import Database from "better-sqlite3"
import path from "path"
import fs from "fs"

const dbPath = path.join(process.cwd(), "auth.db")

// Delete existing database to start fresh
if (fs.existsSync(dbPath)) {
  console.log("Removing existing database...")
  fs.unlinkSync(dbPath)
}

console.log(`Setting up Better Auth database at: ${dbPath}`)

const db = new Database(dbPath)

// Create the users table
db.exec(`
  CREATE TABLE user (
    id TEXT PRIMARY KEY,
    email TEXT NOT NULL UNIQUE,
    emailVerified INTEGER NOT NULL DEFAULT 0,
    name TEXT,
    createdAt INTEGER NOT NULL,
    updatedAt INTEGER NOT NULL,
    image TEXT
  );
`)
console.log("Created 'user' table")

// Create the sessions table with the required 'token' column
db.exec(`
  CREATE TABLE session (
    id TEXT PRIMARY KEY,
    userId TEXT NOT NULL,
    token TEXT NOT NULL UNIQUE,
    expiresAt INTEGER NOT NULL,
    ipAddress TEXT,
    userAgent TEXT,
    createdAt INTEGER NOT NULL,
    updatedAt INTEGER NOT NULL,
    FOREIGN KEY (userId) REFERENCES user(id) ON DELETE CASCADE
  );
`)
console.log("Created 'session' table with token column")

// Create the accounts table (for password storage)
db.exec(`
  CREATE TABLE account (
    id TEXT PRIMARY KEY,
    userId TEXT NOT NULL,
    accountId TEXT NOT NULL,
    providerId TEXT NOT NULL,
    accessToken TEXT,
    refreshToken TEXT,
    idToken TEXT,
    expiresAt INTEGER,
    password TEXT,
    createdAt INTEGER NOT NULL,
    updatedAt INTEGER NOT NULL,
    FOREIGN KEY (userId) REFERENCES user(id) ON DELETE CASCADE
  );
`)
console.log("Created 'account' table")

// Create the verification table (for email verification)
db.exec(`
  CREATE TABLE verification (
    id TEXT PRIMARY KEY,
    identifier TEXT NOT NULL,
    value TEXT NOT NULL,
    expiresAt INTEGER NOT NULL,
    createdAt INTEGER NOT NULL,
    updatedAt INTEGER NOT NULL
  );
`)
console.log("Created 'verification' table")

// Create indexes for better performance
db.exec(`
  CREATE INDEX idx_session_userId ON session(userId);
  CREATE INDEX idx_session_token ON session(token);
  CREATE INDEX idx_account_userId ON account(userId);
  CREATE INDEX idx_verification_identifier ON verification(identifier);
`)
console.log("Created indexes")

db.close()

console.log("\nBetter Auth database setup complete!")
console.log("All required tables and columns have been created.")
console.log("You can now start the Next.js development server.")
