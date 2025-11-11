# 🚀 How to Start Backend Server

## Quick Start

### Option 1: Using uvicorn directly

```bash
cd backend
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

**Important:** Use `--host 0.0.0.0` to make it accessible from all interfaces.

### Option 2: Using the start script (Windows)

```bash
cd backend
.\start.bat
```

### Option 3: Using Python directly

```bash
cd backend
python -m uvicorn app.main:app --reload
```

## Verify Backend is Running

### Test 1: Health Check
```bash
curl http://localhost:8000/health
```

Should return: `{"status":"healthy","database":"connected"}`

### Test 2: API Docs
Open in browser: `http://localhost:8000/api/docs`

### Test 3: Root Endpoint
```bash
curl http://localhost:8000/
```

Should return API information.

## Common Issues

### Port Already in Use

If port 8000 is already in use:

```bash
# Find process using port 8000
netstat -ano | findstr :8000

# Kill the process (replace PID)
taskkill /PID <PID> /F
```

### Backend Not Accessible

Make sure you're using `--host 0.0.0.0`:

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Database Connection Error

Make sure database is initialized:

```bash
cd backend
python init_comprehensive_data.py
```

## Current Status

✅ Backend is running on port 8000
✅ Health endpoint working
✅ CORS configured
✅ Login endpoint working

## Next Steps

1. Make sure backend is running with `--host 0.0.0.0`
2. Test connection: `http://localhost:3000/test-connection`
3. Try login: `http://localhost:3000/login`


