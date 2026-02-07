# Quick Test Guide - Session Persistence Fix

## 1. Verify Fix Applied
```bash
# Check database is clean (should show 0 sessions)
python clear_old_sessions.py
```

**Expected output:**
```
[SESSIONS] Current session count: 0
[SUCCESS] BETTER_AUTH_SECRET matches: 1RtjgYz5V0...VeQD
```

## 2. Start Servers

**Terminal 1 - Frontend:**
```bash
cd frontend
npm run dev
```

**Terminal 2 - Backend:**
```bash
cd backend
uvicorn main:app --reload --port 8000
```

## 3. Test in Browser

1. **Open:** http://localhost:3000/login
2. **Login with:**
   - Email: `test@example.com` (or `deewanjaswant@gmail.com`)
   - Password: [your password]

3. **Verify Cookies (DevTools > Application > Cookies):**
   - `better-auth.session_token` ✅
   - `better-auth.session_data` ✅

4. **Test Navigation:**
   - Should land on /tasks (NOT redirect to /login)
   - Navbar should show user menu
   - Page reload should preserve session

## 4. Automated Test (Optional)

```bash
python test_auth_flow.py
```

Enter password when prompted. All tests should PASS.

## Expected Results

| Action | Before Fix | After Fix |
|--------|-----------|-----------|
| Login | 200 OK | 200 OK ✅ |
| Cookies | 1 (token only) | 2 (token + data) ✅ |
| useSession() | null ❌ | session object ✅ |
| /tasks | redirects to /login ❌ | loads normally ✅ |
| Reload | loses session ❌ | keeps session ✅ |

## Troubleshooting

**Still redirecting?**
1. Check cookies in DevTools (must have BOTH)
2. Clear browser cache and cookies
3. Run `clear_old_sessions.py` again
4. Restart frontend server

**Backend 401?**
1. Check BETTER_AUTH_SECRET matches (run `clear_old_sessions.py`)
2. Check token in DevTools cookies
3. Verify backend logs for JWT errors

**Need Help?**
See `AUTH_VERIFICATION_GUIDE.md` for detailed troubleshooting.

---

**Status:** Database cleaned ✅ | Config verified ✅ | Ready to test ⏳
