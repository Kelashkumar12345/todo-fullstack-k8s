#!/usr/bin/env node
/**
 * Auth & Security Guardian - Frontend Auth Configuration Verifier
 * ================================================================
 * Verifies Better Auth configuration meets security requirements.
 */

const fs = require('fs');
const path = require('path');

console.log('=' .repeat(70));
console.log('AUTH & SECURITY GUARDIAN - Frontend Config Verification');
console.log('='.repeat(70));

// Read auth.ts
const authTsPath = path.join(__dirname, 'lib', 'auth.ts');
const authTs = fs.readFileSync(authTsPath, 'utf8');

// Read auth-client.ts
const authClientPath = path.join(__dirname, 'lib', 'auth-client.ts');
const authClient = fs.readFileSync(authClientPath, 'utf8');

// Read .env
const envPath = path.join(__dirname, '.env');
const env = fs.readFileSync(envPath, 'utf8');

let checks = [];

// Check 1: cookieCache enabled
const hasCookieCache = authTs.includes('cookieCache') &&
                       authTs.includes('enabled: true');
checks.push({
  name: 'cookieCache enabled',
  pass: hasCookieCache,
  critical: true,
  fix: 'Add cookieCache: { enabled: true } to session config'
});

// Check 2: credentials: "include"
const hasCredentials = authClient.includes('credentials: "include"') ||
                       authClient.includes("credentials: 'include'");
checks.push({
  name: 'credentials: "include" in auth-client',
  pass: hasCredentials,
  critical: true,
  fix: 'Add fetchOptions: { credentials: "include" } to createAuthClient'
});

// Check 3: BETTER_AUTH_SECRET in .env
const hasSecret = env.includes('BETTER_AUTH_SECRET=');
checks.push({
  name: 'BETTER_AUTH_SECRET in .env',
  pass: hasSecret,
  critical: true,
  fix: 'Add BETTER_AUTH_SECRET=<secret> to frontend/.env'
});

// Check 4: Session expiry set
const hasExpiry = authTs.includes('expiresIn:');
checks.push({
  name: 'Session expiry configured',
  pass: hasExpiry,
  critical: false,
  fix: 'Add expiresIn to session config (recommended: 7 days)'
});

// Check 5: baseURL configured
const hasBaseUrl = authClient.includes('baseURL:');
checks.push({
  name: 'baseURL configured',
  pass: hasBaseUrl,
  critical: false,
  fix: 'Add baseURL to createAuthClient config'
});

// Print results
console.log('\n[VERIFICATION RESULTS]\n');

let allCriticalPass = true;
let allPass = true;

checks.forEach((check, i) => {
  const icon = check.pass ? '[OK]' : (check.critical ? '[FAIL]' : '[WARN]');
  const status = check.pass ? 'PASS' : 'FAIL';

  console.log(`${i + 1}. ${check.name}`);
  console.log(`   Status: ${icon} ${status}`);
  console.log(`   Critical: ${check.critical ? 'YES' : 'NO'}`);

  if (!check.pass) {
    console.log(`   Fix: ${check.fix}`);
    if (check.critical) allCriticalPass = false;
    allPass = false;
  }
  console.log();
});

console.log('='.repeat(70));
if (allPass) {
  console.log('[SUCCESS] All checks passed! Frontend auth configuration is secure.');
} else if (allCriticalPass) {
  console.log('[WARNING] Critical checks passed, but some recommendations not met.');
} else {
  console.log('[BLOCKED] Critical checks failed! Fix issues before proceeding.');
  process.exit(1);
}
console.log('='.repeat(70));

// Additional info
console.log('\n[CONFIGURATION DETAILS]\n');

// Extract session config
const sessionMatch = authTs.match(/session:\s*{([^}]+)}/s);
if (sessionMatch) {
  console.log('Session Config:');
  const sessionConfig = sessionMatch[1];
  const expiresInMatch = sessionConfig.match(/expiresIn:\s*([^,\n]+)/);
  const updateAgeMatch = sessionConfig.match(/updateAge:\s*([^,\n]+)/);

  if (expiresInMatch) {
    console.log(`  - expiresIn: ${expiresInMatch[1].trim()}`);
  }
  if (updateAgeMatch) {
    console.log(`  - updateAge: ${updateAgeMatch[1].trim()}`);
  }
}

// Extract cookieCache config
const cookieCacheMatch = authTs.match(/cookieCache:\s*{([^}]+)}/s);
if (cookieCacheMatch) {
  console.log('\nCookie Cache Config:');
  const cacheConfig = cookieCacheMatch[1];
  const enabledMatch = cacheConfig.match(/enabled:\s*(\w+)/);
  const maxAgeMatch = cacheConfig.match(/maxAge:\s*([^,\n]+)/);

  if (enabledMatch) {
    console.log(`  - enabled: ${enabledMatch[1]}`);
  }
  if (maxAgeMatch) {
    console.log(`  - maxAge: ${maxAgeMatch[1].trim()}`);
  }
}

console.log('\n' + '='.repeat(70));
console.log('Next: Run clear_old_sessions.py to clear old sessions');
console.log('='.repeat(70) + '\n');
