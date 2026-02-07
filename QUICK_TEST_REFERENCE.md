# Quick Test Reference Card

## 🚀 Run Tests NOW

```powershell
# PowerShell (RECOMMENDED)
.\run_session_tests.ps1 -Password "your_password"

# OR Command Prompt
run_session_tests.bat your_password

# OR Manual
$env:TEST_USER_EMAIL="deewanjaswant@gmail.com"
$env:TEST_USER_PASS="your_password"
pytest tests\e2e\test_session_debug.py -v -s --headed --slowmo=500
```

## 📂 Results Location

After test completes:
- **Screenshots:** `test-results\screenshots\`
- **Network Logs:** `test-results\*.json`
- **Videos:** `test-results\videos\`

## 🔍 What Tests Check

1. ✅ **Login works** - Does POST /api/auth/sign-in return 200?
2. ✅ **Cookies set** - Are session_token and session_data present?
3. ✅ **Redirect works** - Goes to /tasks, not stuck on /login?
4. ✅ **Session valid** - Does GET /api/auth/get-session return user?
5. ✅ **Navigation works** - Can navigate to /tasks without redirect?
6. ✅ **Reload works** - Does session survive page reload?

## 🐛 Quick Debug

### If Test 1 Fails
→ Check: Login response status and cookies
→ Look at: `03_after_submit_*.png` + `session_debug_network.json`

### If Test 2 Fails
→ Check: Session API response
→ Look at: `05_after_session_api_test_*.png` + console logs

### If Test 3 Fails
→ Check: URL after navigation
→ Look at: `08_after_tasks_navigation_*.png` + navigation logs

## 📊 Pass/Fail Criteria

**SUCCESS:** All 4 tests show PASSED
**FAILURE:** Any test shows FAILED (check screenshots + logs)

## 🔧 Common Fixes

| Issue | Location | Fix |
|-------|----------|-----|
| Cookies not set | Backend | Add Set-Cookie headers |
| Cookies not sent | Config | Fix domain/SameSite |
| Session invalid | Backend | Check session storage |
| Frontend redirect | Frontend | Fix useSession() hook |

## 📞 Need Help?

- Full guide: `RUN_SESSION_DEBUG_TESTS.md`
- Test docs: `tests\e2e\README.md`
- Summary: `SESSION_DEBUG_TEST_SUMMARY.md`

## ⏱️ Expected Runtime

- All tests: ~10-15 minutes (visible browser)
- Headless: ~5-8 minutes

---

**Ready?** Run the command above with your password!
