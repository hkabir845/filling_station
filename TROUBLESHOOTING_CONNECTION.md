# 🔧 Troubleshooting Backend Connection Issues

## ✅ Backend Status: WORKING

All backend tests pass:
- ✅ Health endpoint: Working
- ✅ CORS: Configured correctly
- ✅ Login endpoint: Working
- ✅ Server binding: Correct

## 🔍 Diagnostic Steps

### Step 1: Test Connection Page

I've created a diagnostic page. Access it:

```
http://localhost:3000/test-connection
```

This will test:
1. Health endpoint connection
2. CORS preflight
3. Login endpoint

### Step 2: Check Browser Console

1. Open browser DevTools (F12)
2. Go to Console tab
3. Look for errors when loading login page
4. Check Network tab for failed requests

### Step 3: Verify Backend is Running

```bash
# Check if backend is running
curl http://localhost:8000/health

# Should return: {"status":"healthy","database":"connected"}
```

### Step 4: Check Frontend is Running

```bash
# Check if frontend is running
curl http://localhost:3000

# Should return HTML
```

### Step 5: Test from Browser Console

Open browser console (F12) and run:

```javascript
// Test health endpoint
fetch('http://localhost:8000/health')
  .then(r => r.json())
  .then(console.log)
  .catch(console.error)

// Test login endpoint
fetch('http://localhost:8000/api/auth/login', {
  method: 'POST',
  headers: {'Content-Type': 'application/x-www-form-urlencoded'},
  body: 'username=admin&password=admin123'
})
  .then(r => r.json())
  .then(console.log)
  .catch(console.error)
```

## 🐛 Common Issues & Fixes

### Issue 1: CORS Error in Browser

**Symptom:** Browser console shows CORS error

**Fix:** 
- Backend CORS is already configured
- Make sure backend is running
- Clear browser cache
- Try incognito mode

### Issue 2: Network Error

**Symptom:** "Failed to fetch" or "Network error"

**Fix:**
1. Check backend is running: `curl http://localhost:8000/health`
2. Check firewall isn't blocking port 8000
3. Try accessing backend directly: `http://localhost:8000/api/docs`

### Issue 3: Frontend Not Running

**Symptom:** Can't access `http://localhost:3000`

**Fix:**
```bash
cd frontend
npm run dev
```

### Issue 4: Browser Cache

**Symptom:** Old error messages persist

**Fix:**
1. Hard refresh: Ctrl+Shift+R (Windows) or Cmd+Shift+R (Mac)
2. Clear browser cache
3. Try incognito/private mode

### Issue 5: Port Already in Use

**Symptom:** Backend won't start

**Fix:**
```bash
# Find process using port 8000
netstat -ano | findstr :8000

# Kill the process (replace PID with actual process ID)
taskkill /PID <PID> /F
```

## 🚀 Quick Fix Checklist

- [ ] Backend is running (`curl http://localhost:8000/health`)
- [ ] Frontend is running (`curl http://localhost:3000`)
- [ ] No firewall blocking port 8000
- [ ] Browser cache cleared
- [ ] Tried incognito mode
- [ ] Checked browser console for errors
- [ ] Tested connection page: `http://localhost:3000/test-connection`

## 📝 Next Steps

1. **Access test page:** `http://localhost:3000/test-connection`
2. **Check results** - All should be green ✅
3. **If tests pass but login still fails:**
   - Clear browser cache
   - Try incognito mode
   - Check browser console for specific errors

## 🔧 Manual Test

If the test page works but login doesn't, try this in browser console:

```javascript
// Direct login test
fetch('http://localhost:8000/api/auth/login', {
  method: 'POST',
  headers: {
    'Content-Type': 'application/x-www-form-urlencoded',
  },
  body: 'username=admin&password=admin123'
})
  .then(r => {
    console.log('Status:', r.status)
    return r.json()
  })
  .then(data => {
    console.log('Response:', data)
    if (data.access_token) {
      console.log('✅ Login successful!')
      localStorage.setItem('access_token', data.access_token)
      window.location.href = '/dashboard'
    }
  })
  .catch(err => {
    console.error('❌ Error:', err)
  })
```

If this works, the issue is in the login page code. If it doesn't, there's a network/CORS issue.

---

**Status:** Backend is working correctly. Issue is likely frontend-side or browser-related.


