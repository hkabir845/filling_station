# Login Troubleshooting Guide

## ✅ Backend Status: WORKING

The backend login endpoint is working correctly:
- ✅ Admin user exists in database
- ✅ Password verification works
- ✅ Login endpoint returns tokens successfully

## 🔍 Frontend Troubleshooting

### Step 1: Check Backend is Running

Make sure your backend server is running:
```bash
cd backend
python -m uvicorn app.main:app --reload
```

You should see:
```
INFO:     Uvicorn running on http://127.0.0.1:8000
```

### Step 2: Check Frontend API URL

The frontend should be calling:
- **URL**: `http://localhost:8000/api/auth/login`
- **Method**: POST
- **Content-Type**: `application/x-www-form-urlencoded`

### Step 3: Check Browser Console

1. Open your browser's Developer Tools (F12)
2. Go to the **Console** tab
3. Try to login
4. Check for any error messages

Common errors:
- **CORS Error**: Backend not allowing frontend origin
- **Network Error**: Backend not running or wrong URL
- **401 Unauthorized**: Wrong username/password

### Step 4: Check Network Tab

1. Open Developer Tools (F12)
2. Go to **Network** tab
3. Try to login
4. Find the `/auth/login` request
5. Check:
   - **Request URL**: Should be `http://localhost:8000/api/auth/login`
   - **Status Code**: Should be `200` for success
   - **Request Payload**: Should have `username` and `password`

### Step 5: Verify Credentials

**Correct Login Credentials:**
- Username: `admin`
- Password: `admin123`

**Other Users:**
- Accountant: `accountant` / `acc123`
- Cashier: `cashier1` / `cash123`

### Step 6: Test Backend Directly

Run the test script:
```bash
cd backend
python test_login.py
```

Expected output:
```
✅ LOGIN SUCCESSFUL!
Access Token: eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
Token Type: bearer
User: admin (admin)
```

## 🔧 Common Issues & Solutions

### Issue 1: "Cannot connect to server"

**Solution:**
- Make sure backend is running on port 8000
- Check if port 8000 is not blocked by firewall
- Verify backend URL in frontend `.env` file

### Issue 2: CORS Error

**Solution:**
- Backend CORS is already configured in `app/main.py`
- Make sure frontend is running on `http://localhost:3000` or `http://localhost:3001`
- Check CORS allowed origins in backend

### Issue 3: "Incorrect username or password"

**Solution:**
- Double-check username and password (case-sensitive)
- Make sure you're using: `admin` / `admin123`
- If still failing, check database directly:
  ```bash
  cd backend
  python -c "from app.database import SessionLocal; from app.models.user import User; db = SessionLocal(); admin = db.query(User).filter(User.username == 'admin').first(); print(f'Admin exists: {admin is not None}'); db.close()"
  ```

### Issue 4: 401 Unauthorized

**Solution:**
- Check if user is active in database
- Verify password hash is correct
- Check backend logs for error messages

### Issue 5: Token Not Stored

**Solution:**
- Check browser localStorage is enabled
- Open DevTools → Application → Local Storage
- After login, you should see:
  - `access_token`
  - `refresh_token`
  - `user`

## 🚀 Quick Fix: Reset Admin Password

If you need to reset the admin password:

```python
# Run this in Python console in backend directory
from app.database import SessionLocal
from app.models.user import User
from app.utils.security import get_password_hash

db = SessionLocal()
admin = db.query(User).filter(User.username == 'admin').first()
if admin:
    admin.hashed_password = get_password_hash('admin123')
    db.commit()
    print("✅ Admin password reset successfully")
else:
    print("❌ Admin user not found")
db.close()
```

## 📝 Debug Steps

1. **Check Backend Logs**
   - Look for any error messages when login is attempted
   - Check for database connection issues

2. **Check Frontend Logs**
   - Open browser console (F12)
   - Look for JavaScript errors
   - Check network requests

3. **Test API Directly**
   - Use Postman or curl:
   ```bash
   curl -X POST http://localhost:8000/api/auth/login \
     -H "Content-Type: application/x-www-form-urlencoded" \
     -d "username=admin&password=admin123"
   ```

4. **Verify Environment Variables**
   - Check `frontend/.env.local` or `.env`
   - Should have: `NEXT_PUBLIC_API_BASE_URL=http://localhost:8000/api`

## ✅ Verification Checklist

- [ ] Backend is running on port 8000
- [ ] Frontend is running on port 3000/3001
- [ ] Admin user exists in database
- [ ] Password verification works
- [ ] API endpoint is accessible
- [ ] No CORS errors in browser console
- [ ] Network request shows 200 status
- [ ] Tokens are stored in localStorage

## 🆘 Still Having Issues?

If you're still having problems, please provide:
1. Browser console error messages
2. Network tab request/response details
3. Backend server logs
4. Steps you've already tried



