import fs from "fs"
import path from "path"

const dbPath = path.join(process.cwd(), "auth.db")

// Delete existing database files
const filesToDelete = [
  dbPath,
  `${dbPath}-shm`,
  `${dbPath}-wal`,
  `${dbPath}-journal`
]

console.log("Removing existing database files...")
for (const file of filesToDelete) {
  try {
    if (fs.existsSync(file)) {
      fs.unlinkSync(file)
      console.log(`Deleted: ${file}`)
    }
  } catch (error: any) {
    console.log(`Could not delete ${file}: ${error.message}`)
  }
}

console.log("\nDatabase reset complete. The database will be recreated on next Better Auth initialization.")
console.log("Please restart the Next.js dev server to ensure fresh initialization.")
