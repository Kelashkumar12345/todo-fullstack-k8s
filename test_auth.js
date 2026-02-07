#!/usr/bin/env node

/**
 * Test script to verify signup and login functionality
 */

const http = require('http');
const https = require('https');
const fs = require('fs');
const path = require('path');

async function testSignupAndLogin() {
    console.log('Testing Signup and Login functionality...\n');

    // Test data
    const testEmail = `testuser_${Date.now()}@example.com`;
    const testPassword = 'password123';
    const testName = 'Test User';

    console.log(`Using test email: ${testEmail}`);

    // Step 1: Try to signup
    console.log('\n1. Testing Signup...');
    try {
        const signupResponse = await makeRequest({
            hostname: 'localhost',
            port: 3000,
            path: '/api/auth/sign-up/email',
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'Origin': 'http://localhost:3000'
            }
        }, {
            email: testEmail,
            password: testPassword,
            name: testName
        });

        console.log('Signup response:', signupResponse);

        if (signupResponse?.error) {
            console.log(`Signup failed: ${signupResponse.error.message}`);
        } else {
            console.log('✓ Signup successful!');
        }
    } catch (error) {
        console.log(`Signup error: ${error.message}`);
    }

    // Step 2: Try to login with the same credentials
    console.log('\n2. Testing Login...');
    try {
        const loginResponse = await makeRequest({
            hostname: 'localhost',
            port: 3000,
            path: '/api/auth/sign-in/email',
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'Origin': 'http://localhost:3000'
            }
        }, {
            email: testEmail,
            password: testPassword
        });

        console.log('Login response:', loginResponse);

        if (loginResponse?.error) {
            console.log(`Login failed: ${loginResponse.error.message}`);
        } else {
            console.log('✓ Login successful!');
        }
    } catch (error) {
        console.log(`Login error: ${error.message}`);
    }

    console.log('\nTest completed!');
}

function makeRequest(options, data) {
    return new Promise((resolve, reject) => {
        const req = http.request(options, (res) => {
            let responseData = '';

            res.on('data', (chunk) => {
                responseData += chunk;
            });

            res.on('end', () => {
                try {
                    const parsed = JSON.parse(responseData);
                    resolve(parsed);
                } catch (e) {
                    resolve(responseData);
                }
            });
        });

        req.on('error', (error) => {
            reject(error);
        });

        if (data) {
            req.write(JSON.stringify(data));
        }

        req.end();
    });
}

// Run the test
testSignupAndLogin().catch(console.error);