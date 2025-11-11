# 🏢 Multi-Tenant Architecture Patterns - Complete Guide

## Understanding Multi-Tenant Patterns

You're correct that many multi-tenant applications use **subdomain-based routing** and **separate schemas**. However, there are actually **multiple valid multi-tenant patterns**, each with different trade-offs.

## 📊 Multi-Tenant Architecture Patterns

### Pattern 1: Shared Database, Shared Schema (Current Implementation)
**What we have now:**
- ✅ Single database
- ✅ Single schema (all tables shared)
- ✅ Data isolation via `company_id` foreign key
- ✅ Row-level security

**Pros:**
- ✅ Simple to implement and maintain
- ✅ Cost-effective (single database)
- ✅ Easy to add new tenants
- ✅ Shared codebase
- ✅ Easy to run cross-tenant analytics

**Cons:**
- ❌ Less isolation (all data in same tables)
- ❌ Harder to customize per tenant
- ❌ Potential performance issues at scale
- ❌ Backup/restore affects all tenants

**Used by:** Many SaaS apps (Salesforce, Slack, GitHub)

---

### Pattern 2: Shared Database, Separate Schemas (What You're Thinking Of)
**What you're describing:**
- ✅ Single database
- ✅ Separate schema per tenant (`company1`, `company2`, etc.)
- ✅ Complete schema isolation
- ✅ Subdomain-based routing

**Pros:**
- ✅ Better data isolation
- ✅ Can customize schema per tenant
- ✅ Easier to migrate individual tenants
- ✅ Better performance (can optimize per schema)
- ✅ Subdomain routing (`company1.app.com`)

**Cons:**
- ❌ More complex to manage
- ❌ Schema migrations affect all tenants
- ❌ More database connections
- ❌ Harder to run cross-tenant queries

**Used by:** Some enterprise SaaS apps

---

### Pattern 3: Separate Databases (One DB Per Tenant)
**Most isolated:**
- ✅ Separate database per tenant
- ✅ Complete isolation
- ✅ Can use different database engines
- ✅ Easy to move tenants to different servers

**Pros:**
- ✅ Maximum isolation
- ✅ Easy to backup/restore individual tenants
- ✅ Can scale tenants independently
- ✅ No cross-tenant data leakage risk

**Cons:**
- ❌ Most expensive (many databases)
- ❌ Complex to manage
- ❌ Harder to deploy updates
- ❌ More infrastructure

**Used by:** Enterprise applications with strict compliance needs

---

### Pattern 4: Hybrid Approach
**Best of both worlds:**
- ✅ Separate databases for large tenants
- ✅ Shared database for small tenants
- ✅ Subdomain-based routing
- ✅ Automatic tenant detection

**Used by:** Large-scale SaaS platforms

---

## 🔍 Current Implementation Analysis

### What We Have: Pattern 1 (Shared Database, Shared Schema)

**Current Architecture:**
```
Database: erp_filling_station.db
Schema: public (default)
Tables: station, tank, customer, invoice, etc.
Isolation: company_id foreign key
Routing: Username-based (not subdomain-based)
```

**How It Works:**
1. User logs in with username/password
2. JWT token includes `company_id`
3. All API queries filter by `company_id`
4. Data is isolated at the application level

**Example:**
```python
# Current approach
@router.get("/stations")
def get_stations(current_user: User):
    company_id = current_user.company_id
    stations = db.query(Station).filter(
        Station.company_id == company_id
    ).all()
    return stations
```

---

## 🎯 What You're Describing: Pattern 2 (Separate Schemas + Subdomains)

### Subdomain-Based Routing

**How it would work:**
```
company1.app.com → Tenant: company1 → Schema: company1
company2.app.com → Tenant: company2 → Schema: company2
admin.app.com → Admin panel
```

**Database Structure:**
```
Database: erp_filling_station
├── Schema: company1
│   ├── station
│   ├── tank
│   ├── customer
│   └── ...
├── Schema: company2
│   ├── station
│   ├── tank
│   ├── customer
│   └── ...
└── Schema: public (shared)
    ├── company (tenant registry)
    └── subscription_plan
```

**Implementation:**
```python
# Subdomain-based approach
def get_tenant_from_subdomain(request):
    subdomain = request.headers.get('Host').split('.')[0]
    return subdomain  # e.g., "company1"

def get_db_for_tenant(tenant_name):
    # Connect to tenant-specific schema
    engine = create_engine(
        f"postgresql://user:pass@localhost/erp_db",
        connect_args={"options": f"-csearch_path={tenant_name},public"}
    )
    return SessionLocal(bind=engine)
```

---

## 🔄 Migration Path: Current → Subdomain + Separate Schemas

If you want to migrate to subdomain-based routing with separate schemas, here's what needs to change:

### 1. Subdomain Detection Middleware

```python
# backend/app/middleware/tenant_resolver.py
from fastapi import Request, HTTPException
from app.database import get_db
from app.models.company import Company

def get_tenant_from_request(request: Request) -> str:
    """Extract tenant from subdomain"""
    host = request.headers.get("host", "")
    subdomain = host.split(".")[0]
    
    # Validate tenant exists
    db = next(get_db())
    company = db.query(Company).filter(
        Company.subdomain == subdomain,
        Company.is_deleted == False
    ).first()
    
    if not company:
        raise HTTPException(status_code=404, detail="Tenant not found")
    
    return company.subdomain
```

### 2. Dynamic Database Connection

```python
# backend/app/database/tenant_db.py
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

TENANT_DB_CACHE = {}

def get_tenant_db(tenant_name: str):
    """Get database session for specific tenant schema"""
    if tenant_name not in TENANT_DB_CACHE:
        engine = create_engine(
            DATABASE_URL,
            connect_args={
                "options": f"-csearch_path={tenant_name},public"
            }
        )
        TENANT_DB_CACHE[tenant_name] = sessionmaker(bind=engine)
    
    return TENANT_DB_CACHE[tenant_name]()
```

### 3. Schema Creation on Tenant Signup

```python
# backend/app/services/tenant_service.py
def create_tenant_schema(company_id: int, subdomain: str):
    """Create separate schema for new tenant"""
    from sqlalchemy import text
    
    db = get_db()
    
    # Create schema
    db.execute(text(f"CREATE SCHEMA IF NOT EXISTS {subdomain}"))
    
    # Copy table structure to new schema
    # (This is complex - need to create all tables in new schema)
    
    # Update company record with subdomain
    company = db.query(Company).filter(Company.id == company_id).first()
    company.subdomain = subdomain
    db.commit()
```

### 4. Frontend Subdomain Routing

```typescript
// frontend/src/lib/tenant.ts
export function getTenantFromHost(): string {
  const host = window.location.hostname;
  const parts = host.split('.');
  return parts[0]; // e.g., "company1" from "company1.app.com"
}

export function getApiUrl(): string {
  const tenant = getTenantFromHost();
  return `https://api.app.com/${tenant}`;
  // Or: return `https://${tenant}.api.app.com`;
}
```

---

## 🤔 Which Pattern Should You Use?

### Use Current Pattern (Shared Schema) If:
- ✅ You're building an MVP or early-stage SaaS
- ✅ You want simple, cost-effective solution
- ✅ You don't need per-tenant customization
- ✅ You want easy cross-tenant analytics
- ✅ You have < 1000 tenants

### Use Separate Schemas + Subdomains If:
- ✅ You need better isolation
- ✅ You want per-tenant customization
- ✅ You have compliance requirements
- ✅ You want subdomain branding (`company1.app.com`)
- ✅ You have > 1000 tenants
- ✅ You need to migrate tenants independently

### Use Separate Databases If:
- ✅ You have strict compliance (HIPAA, SOC2)
- ✅ You have enterprise customers
- ✅ You need maximum isolation
- ✅ You have budget for multiple databases
- ✅ You need to scale tenants independently

---

## 💡 Recommendation

**For your ERP Filling Station application:**

1. **Current Pattern is Fine For:**
   - MVP and early customers
   - Cost-effective scaling
   - Simple maintenance

2. **Consider Migrating To Subdomain + Separate Schemas If:**
   - You get enterprise customers
   - You need better isolation
   - You want subdomain branding
   - You have compliance requirements

3. **Hybrid Approach (Best of Both):**
   - Use shared schema for small/medium tenants
   - Use separate schema for enterprise tenants
   - Subdomain routing for all
   - Automatic promotion to separate schema when needed

---

## 🚀 Next Steps

**Option 1: Keep Current Implementation**
- ✅ Already working
- ✅ Simple to maintain
- ✅ Good for MVP/early stage

**Option 2: Add Subdomain Support (Keep Shared Schema)**
- Add subdomain detection
- Route based on subdomain
- Still use `company_id` filtering
- Easier migration path

**Option 3: Full Migration to Separate Schemas**
- Implement subdomain routing
- Create schema per tenant
- Migrate existing data
- More complex but better isolation

---

## 📚 References

- **Salesforce:** Uses shared database, shared schema
- **Shopify:** Uses separate databases for large merchants
- **GitHub:** Uses shared database, shared schema
- **Slack:** Uses shared database, shared schema
- **Zendesk:** Uses separate schemas per tenant

---

**Would you like me to:**
1. ✅ Keep current implementation (it's valid!)
2. 🔄 Add subdomain-based routing (keep shared schema)
3. 🏗️ Implement separate schemas per tenant
4. 📊 Show you a hybrid approach

Let me know which direction you'd like to go!


