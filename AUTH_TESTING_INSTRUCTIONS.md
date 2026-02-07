# Authentication Testing Instructions

## Manual Browser Testing Steps

To test the signup and login functionality, follow these steps in your browser:

### 1. **Open Browser**
- Navigate to: http://localhost:3000

### 2. **Test Signup**
- Click on "Sign up" link or go to: http://localhost:3000/signup
- Fill in the signup form with:
  - Name: Any name (optional)
  - Email: A valid email address
  - Password: At least 8 characters
  - Confirm Password: Same as password
- Click "Create Account"
- Verify: You should be redirected to /tasks page with a success message

### 3. **Test Login**
- Go to: http://localhost:3000/login
- Enter the credentials you used during signup:
  - Email: The email you registered with
  - Password: The password you created
- Click "Sign In"
- Verify: You should be redirected to /tasks page with a success message

### 4. **Test Session Persistence**
- After logging in, navigate to different pages (e.g., /tasks, /profile if available)
- Close the browser and reopen it
- Visit http://localhost:3000/tasks - you should still be logged in
- The session should persist until explicitly logged out or expired

### 5. **Test Backend API Protection**
- Try accessing protected API endpoints directly (e.g., http://localhost:8000/api/tasks)
- You should receive 401/403 errors without proper authentication
- When authenticated, API calls from the frontend should work properly

## Expected Results
- ✅ Signup form accepts valid credentials and redirects to tasks page
- ✅ Login form accepts valid credentials and redirects to tasks page
- ✅ Session persists across page navigation
- ✅ Authentication works seamlessly between frontend and backend
- ✅ API calls are properly authenticated with session tokens

## Troubleshooting
If you encounter issues:
1. Check browser console for JavaScript errors
2. Verify both servers are running (frontend on 3000, backend on 8000)
3. Ensure cookies are enabled in your browser
4. Check that the BETTER_AUTH_SECRET matches between frontend and backend