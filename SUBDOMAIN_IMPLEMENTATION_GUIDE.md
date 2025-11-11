# 🚀 Subdomain-Based Multi-Tenant Implementation Guide

## ✅ Implementation Complete!

Your application now supports **subdomain-based routing with separate schemas** for true multi-tenant SaaS architecture.

## 🏗️ What Was Implemented

### 1. **Backend Changes**

#### ✅ Company Model
- Added `subdomain` field to Company model
- Unique index on subdomain
- Migration script to add subdomain to existing companies

#### ✅ Tenant Resolver Middleware
- Extracts subdomain from request host header
- Validates subdomain against database
- Sets tenant context in request state
- Supports both subdomain and `X-Tenant-Subdomain` header

#### ✅ Tenant Database Management
- Dynamic database connections per tenant schema
- PostgreSQL: Separate schemas per tenant
- SQLite: Falls back to company_id filtering (backward compatible)
- Schema creation on tenant signup

#### ✅ Tenant Service
- Automatic subdomain generation from company name
- Subdomain validation
- Schema setup for new tenants
- Tenant creation with full setup

### 2. **Frontend Changes**

#### ✅ Tenant Utilities
- `getTenantFromHost()` - Extract subdomain from URL
- `getTenantHeaders()` - Get headers with tenant subdomain
- `buildTenantUrl()` - Build tenant-specific URLs
- `redirectToTenant()` - Redirect to tenant subdomain

#### ✅ API Client Updates
- Automatically includes `X-Tenant-Subdomain` header
- Works with both subdomain and header-based routing

## 📋 Current Subdomains

After migration, your companies have subdomains:

- **Company 1**: `mainfillingstationltd`
- **Company 2**: `testcompany2`

## 🔧 How It Works

### Subdomain Detection

**Development (localhost):**
```
company1.localhost:3000 → subdomain: company1
company2.localhost:3000 → subdomain: company2
localhost:3000 → no subdomain (main/admin)
```

**Production:**
```
company1.app.com → subdomain: company1
company2.app.com → subdomain: company2
app.com → no subdomain (main/admin)
```

### Request Flow

1. **Request comes in** → `company1.localhost:3000/api/stations`
2. **Tenant Resolver Middleware** extracts subdomain: `company1`
3. **Validates subdomain** against database
4. **Sets tenant context** in request state
5. **API endpoint** uses tenant-specific database connection
6. **Response** filtered by tenant

### Database Architecture

**PostgreSQL (Production):**
```
Database: erp_filling_station
├── Schema: public (shared tables: company, subscription_plan)
├── Schema: company1
│   ├── station
│   ├── tank
│   ├── customer
│   └── ...
└── Schema: company2
    ├── station
    ├── tank
    ├── customer
    └── ...
```

**SQLite (Development):**
```
Database: erp_filling_station.db
├── Tables: station, tank, customer, etc. (shared)
└── Filtering: company_id (backward compatible)
```

## 🧪 Testing

### 1. Test Subdomain Detection

**Backend:**
```bash
# Test with subdomain header
curl -H "X-Tenant-Subdomain: mainfillingstationltd" http://localhost:8000/api/stations

# Test with host header
curl -H "Host: mainfillingstationltd.localhost:8000" http://localhost:8000/api/stations
```

### 2. Test in Browser

**Setup localhost subdomain (Windows):**
1. Edit `C:\Windows\System32\drivers\etc\hosts`
2. Add:
   ```
   127.0.0.1 mainfillingstationltd.localhost
   127.0.0.1 testcompany2.localhost
   ```

**Access:**
- `http://mainfillingstationltd.localhost:3000` → Company 1
- `http://testcompany2.localhost:3000` → Company 2
- `http://localhost:3000` → Main/Admin

### 3. Test API Endpoints

**With Subdomain:**
```bash
# Company 1 stations
curl -H "X-Tenant-Subdomain: mainfillingstationltd" \
     -H "Authorization: Bearer <token>" \
     http://localhost:8000/api/stations

# Company 2 stations
curl -H "X-Tenant-Subdomain: testcompany2" \
     -H "Authorization: Bearer <token>" \
     http://localhost:8000/api/stations
```

## 🔐 Authentication with Subdomains

### Login Flow

1. User accesses `company1.localhost:3000/login`
2. Frontend extracts subdomain: `company1`
3. Login request includes `X-Tenant-Subdomain` header
4. Backend validates user belongs to that tenant
5. JWT token includes `company_id`
6. User redirected to `company1.localhost:3000/dashboard`

### User Validation

Users are validated against the tenant subdomain:
- User must belong to the company with that subdomain
- Cross-tenant access is blocked

## 📝 Creating New Tenants

### Via API

```bash
POST /api/companies
{
  "company_name": "New Company",
  "subdomain": "newcompany",  # Optional, auto-generated if not provided
  "email": "admin@newcompany.com",
  "currency": "USD"
}
```

**Response:**
- Company created
- Subdomain assigned (or generated)
- Schema created (PostgreSQL)
- Ready to use!

### Via Frontend

1. Admin creates company
2. Subdomain auto-generated from company name
3. Schema automatically created
4. Company ready for use

## 🚀 Deployment

### Development

**Local Setup:**
1. Update `/etc/hosts` (or `C:\Windows\System32\drivers\etc\hosts`)
2. Add subdomain entries
3. Access via subdomains

### Production

**DNS Setup:**
1. Add wildcard DNS: `*.app.com` → Your server IP
2. Configure reverse proxy (Nginx/Apache) to route subdomains
3. SSL certificate for wildcard domain

**Nginx Configuration:**
```nginx
server {
    listen 80;
    server_name *.app.com;
    
    location / {
        proxy_pass http://localhost:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

## 🔄 Migration from Shared Schema

### For Existing Data

**SQLite (Current):**
- No migration needed
- Continues using `company_id` filtering
- Backward compatible

**PostgreSQL (Future):**
1. Run migration script to create schemas
2. Copy data from public schema to tenant schemas
3. Update application to use tenant schemas
4. Remove `company_id` filtering (optional)

## 📊 Benefits

### ✅ Better Isolation
- Complete schema separation (PostgreSQL)
- No cross-tenant data leakage risk
- Easier compliance (HIPAA, SOC2)

### ✅ Subdomain Branding
- `company1.app.com` - Professional appearance
- Custom domains per tenant (future)
- Better user experience

### ✅ Scalability
- Can move tenants to separate databases
- Independent scaling per tenant
- Easier backup/restore per tenant

### ✅ Customization
- Per-tenant schema modifications
- Custom fields per tenant
- Tenant-specific features

## 🐛 Troubleshooting

### Subdomain Not Detected

**Check:**
1. Host header is correct
2. Subdomain exists in database
3. Middleware is running
4. Request includes subdomain

**Debug:**
```python
# In middleware
print(f"Host: {request.headers.get('host')}")
print(f"Subdomain: {subdomain}")
print(f"Company: {company}")
```

### Schema Not Created

**Check:**
1. Database is PostgreSQL (SQLite doesn't support schemas)
2. User has CREATE SCHEMA permission
3. Tenant service ran successfully

**Fix:**
```python
# Manually create schema
from app.database.tenant_db import create_tenant_schema
create_tenant_schema("company1", db)
```

### Cross-Tenant Access

**Prevented by:**
- Tenant resolver middleware
- Database schema isolation
- API filtering by tenant

## 📚 Next Steps

### Recommended Enhancements

1. **Custom Domains**
   - Allow tenants to use their own domains
   - `company1.com` → `company1` tenant

2. **Tenant Admin Panel**
   - Manage subdomain
   - View tenant info
   - Manage schema

3. **Schema Migrations**
   - Per-tenant migrations
   - Version control per schema
   - Rollback support

4. **Monitoring**
   - Per-tenant metrics
   - Usage tracking
   - Performance monitoring

## ✅ Status

**Implementation:** ✅ Complete
**Testing:** ⚠️ Needs testing
**Documentation:** ✅ Complete
**Production Ready:** ⚠️ Needs production testing

---

**Last Updated:** 2025-01-02
**Version:** 2.0.0 (Subdomain Multi-Tenant)


