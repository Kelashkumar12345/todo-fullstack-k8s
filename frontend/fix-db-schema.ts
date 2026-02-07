import Database from "better-sqlite3"
import path from "path"

const dbPath = path.join(process.cwd(), "auth.db")
const db = new Database(dbPath)

console.log("Fixing database schema...")

// Add the missing token column to the session table
try {
  db.exec(`ALTER TABLE session ADD COLUMN token TEXT;`)
  console.log("Added 'token' column to session table")
} catch (error: any) {
  if (error.message.includes("duplicate column name")) {
    console.log("Column 'token' already exists in session table")
  } else {
    console.error("Error adding column:", error.message)
  }
}

// Verify the schema
console.log("\nVerifying session table schema:")
const schema = db.prepare(`PRAGMA table_info(session)`).all()
console.log(schema)

db.close()
console.log("\nDatabase schema fix complete!")
