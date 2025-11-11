# 🚀 Complete Setup Guide - Filling Station ERP

This guide will help you set up and run the Filling Station ERP system from scratch.

## 📋 Prerequisites

Make sure you have the following installed:

- **Python 3.10+** - [Download](https://www.python.org/downloads/)
- **Node.js 18+** - [Download](https://nodejs.org/)
- **PostgreSQL 14+** - [Download](https://www.postgresql.org/download/)
- **Git** - [Download](https://git-scm.com/downloads/)

## 🗄️ Database Setup

### 1. Install PostgreSQL

**Windows:**
- Download and install from official website
- Remember the password you set for `postgres` user

**Mac (using Homebrew):**
```bash
brew install postgresql@14
brew services start postgresql@14
```

**Linux (Ubuntu/Debian):**
```bash
sudo apt update
sudo apt install postgresql postgresql-contrib
sudo systemctl start postgresql
```

### 2. Create Database

```bash
# Connect to PostgreSQL
psql -U postgres

# Inside psql:
CREATE DATABASE filling_station_erp;
CREATE USER erp_user WITH ENCRYPTED PASSWORD 'your_password_here';
GRANT ALL PRIVILEGES ON DATABASE filling_station_erp TO erp_user;
\q
```

## 🔧 Backend Setup (FastAPI)

### 1. Navigate to Backend Directory
```bash
cd backend
```

### 2. Create Virtual Environment

**Windows:**
```bash
python -m venv venv
venv\Scripts\activate
```

**Mac/Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file in the `backend` directory:

```env
# Database Configuration
DATABASE_URL=postgresql://erp_user:your_password_here@localhost:5432/filling_station_erp
DATABASE_TEST_URL=postgresql://erp_user:your_password_here@localhost:5432/filling_station_erp_test

# JWT Secret (Generate a random secret key)
SECRET_KEY=your-super-secret-key-min-32-chars-change-this-in-production
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7

# Application
APP_NAME=Filling Station ERP
APP_VERSION=1.0.0
DEBUG=True
ALLOWED_ORIGINS=http://localhost:3000,http://localhost:3001

# Server
HOST=0.0.0.0
PORT=8000

# Timezone & Currency
TIMEZONE=UTC
DEFAULT_CURRENCY=USD
```

**Generate a secure SECRET_KEY:**
```python
# Run this in Python
import secrets
print(secrets.token_urlsafe(32))
```

### 5. Initialize Database

```bash
# Run database migrations
alembic upgrade head
```

### 6. Run Backend Server

```bash
# Development mode with auto-reload
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Backend is now running at:
- **API:** `http://localhost:8000`
- **Docs:** `http://localhost:8000/api/docs`
- **Alternative Docs:** `http://localhost:8000/api/redoc`

Keep this terminal window open!

## 🎨 Frontend Setup (Next.js)

### 1. Open New Terminal and Navigate to Frontend

```bash
cd frontend
```

### 2. Install Dependencies

```bash
npm install
```

If you encounter any issues, try:
```bash
npm install --legacy-peer-deps
```

### 3. Configure Environment Variables

Create a `.env.local` file in the `frontend` directory:

```env
API_URL=http://localhost:8000
WS_URL=ws://localhost:8000
```

### 4. Run Frontend Server

```bash
npm run dev
```

Frontend is now running at: `http://localhost:3000`

## ✅ Verify Installation

### 1. Check Backend

Open `http://localhost:8000` in your browser. You should see:
```json
{
  "app": "Filling Station ERP",
  "version": "1.0.0",
  "status": "running"
}
```

### 2. Check API Documentation

Visit `http://localhost:8000/api/docs` - You should see interactive API documentation.

### 3. Check Frontend

Visit `http://localhost:3000` - You should be redirected to the login page.

## 🎯 Initial Setup

### 1. Create First User (Admin)

You can create a user via API or directly in the database.

**Option A: Via API (Recommended)**

Use the API docs at `http://localhost:8000/api/docs`:
1. Expand `POST /api/auth/register`
2. Click "Try it out"
3. Enter user data:
```json
{
  "username": "admin",
  "email": "admin@example.com",
  "full_name": "Admin User",
  "role": "admin",
  "password": "admin123"
}
```
4. Click "Execute"

**Option B: Via psql**

```sql
-- Connect to database
psql -U erp_user -d filling_station_erp

-- Create admin user (password: admin123)
INSERT INTO users (username, email, full_name, role, hashed_password, is_active, created_at, updated_at, is_deleted)
VALUES (
  'admin',
  'admin@example.com',
  'Admin User',
  'admin',
  '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5GyYxOUx5JWka',  -- password: admin123
  true,
  NOW(),
  NOW(),
  false
);
```

### 2. Login

1. Go to `http://localhost:3000`
2. Login with:
   - **Username:** `admin`
   - **Password:** `admin123`

### 3. Create Company

You'll need to create a company first. This can be done via API:

```bash
# Get your access token first by logging in
# Then use it in this request

curl -X POST "http://localhost:8000/api/companies" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "My Filling Station",
    "legal_name": "My Filling Station LLC",
    "currency": "USD",
    "fiscal_year_start": "01-01"
  }'
```

### 4. Setup Filling Station Data

Now you can set up your filling station structure:

1. **Create Station** (Location)
2. **Create Tanks** (Storage)
3. **Create Islands** (Pump locations)
4. **Create Dispensers** (Pumps)
5. **Create Meters** (Flow meters)
6. **Create Nozzles** (POS interface)

These can be created via API or (later) via the frontend settings page.

## 🔧 Common Issues & Solutions

### Issue: Database Connection Failed

**Solution:**
- Check PostgreSQL is running: `sudo systemctl status postgresql`
- Verify DATABASE_URL in `.env`
- Test connection: `psql -U erp_user -d filling_station_erp`

### Issue: Port Already in Use

**Solution:**
```bash
# Find process using port 8000
lsof -ti:8000 | xargs kill -9  # Mac/Linux
netstat -ano | findstr :8000   # Windows

# Or use different port
uvicorn app.main:app --reload --port 8001
```

### Issue: Module Not Found

**Solution:**
```bash
# Make sure virtual environment is activated
# Reinstall dependencies
pip install -r requirements.txt
```

### Issue: npm Install Fails

**Solution:**
```bash
# Clear npm cache
npm cache clean --force

# Delete node_modules and package-lock.json
rm -rf node_modules package-lock.json

# Reinstall
npm install --legacy-peer-deps
```

### Issue: Alembic Migration Fails

**Solution:**
```bash
# Drop all tables and recreate
alembic downgrade base
alembic upgrade head

# Or reset database
dropdb filling_station_erp
createdb filling_station_erp
alembic upgrade head
```

## 🚀 Production Deployment

### Backend (FastAPI)

**Using Gunicorn:**
```bash
pip install gunicorn

gunicorn app.main:app \
  --workers 4 \
  --worker-class uvicorn.workers.UvicornWorker \
  --bind 0.0.0.0:8000 \
  --timeout 120
```

**Environment Variables for Production:**
- Set `DEBUG=False`
- Use strong `SECRET_KEY`
- Use production database
- Configure proper `ALLOWED_ORIGINS`
- Use HTTPS

### Frontend (Next.js)

```bash
# Build for production
npm run build

# Start production server
npm start
```

**Or deploy to:**
- Vercel (Recommended for Next.js)
- Netlify
- AWS Amplify
- Docker container

## 📊 Sample Data

To test the system with sample data, you can run:

```bash
# Create sample data script (coming soon)
python scripts/create_sample_data.py
```

This will create:
- Sample company
- Sample users (admin, accountant, cashier)
- Sample filling station with tanks, islands, dispensers, meters, nozzles
- Sample products (Diesel, Petrol)
- Sample customers and vendors

## 🎓 Next Steps

1. **Configure Chart of Accounts** - Set up your accounting structure
2. **Add Products** - Create your fuel products and services
3. **Add Customers** - Import or create customers
4. **Add Vendors** - Set up your suppliers
5. **Configure Tanks** - Link tanks to products
6. **Test POS** - Make a test sale through the cashier interface
7. **Explore Reports** - Check financial reports

## 📚 Additional Resources

- **API Documentation:** `http://localhost:8000/api/docs`
- **Main README:** See `README.md` for detailed features
- **Backend README:** See `backend/README.md` for backend details
- **Frontend README:** See `frontend/README.md` for frontend details

## 🆘 Getting Help

If you encounter issues:

1. Check the logs in terminal windows
2. Check browser console for frontend errors
3. Verify all environment variables
4. Ensure database is running
5. Check API documentation for correct request format

## 🎉 Congratulations!

Your Filling Station ERP system is now up and running! 

Start by exploring the dashboard and creating your first sale in the cashier POS interface.

---

**Need assistance? Feel free to reach out!**

















