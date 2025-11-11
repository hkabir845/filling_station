# 🧪 FSMS - Complete Testing Guide

## ✅ **FRONTEND ERROR FIXED!**

**Issue**: The root page (`/`) was empty, causing "default export is not a React Component" error.

**Solution**: Recreated `frontend/src/app/page.tsx` with proper Next.js component that:
- Uses `'use client'` directive for client-side rendering
- Checks authentication on mount
- Redirects to `/dashboard` if logged in
- Redirects to `/login` if not logged in
- Shows loading spinner during initialization

---

## 🚀 **System Startup Guide**

### **Step 1: Start Backend** (Already Running)
```bash
# Backend is already running on http://localhost:8000
# If you need to restart:
cd backend
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

### **Step 2: Start Frontend**
```bash
cd frontend
npm run dev
```

### **Step 3: Access Application**
- **Frontend**: http://localhost:3000
- **API Docs**: http://localhost:8000/api/docs

---

## 🧪 **Complete Testing Checklist**

### ✅ **1. Authentication & Authorization**

#### **Test Login**
1. Navigate to http://localhost:3000
2. Should redirect to `/login`
3. Try logging in with:
   - **Admin**: `admin` / `admin123`
   - **Accountant**: `accountant` / `acc123`
   - **Cashier**: `cashier1` / `cash123`
4. Should redirect to `/dashboard` after successful login

#### **Test Role-Based Access**
- **As Admin**: Access all pages (should work)
- **As Accountant**: Try accessing `/users` (should fail or hide)
- **As Cashier**: Try accessing `/chart-of-accounts` (should fail or hide)

---

### ✅ **2. Financial Module Testing**

#### **Chart of Accounts**
1. Navigate to `/chart-of-accounts`
2. Verify 36 accounts are displayed
3. Test **Create Account**:
   - Account Name: "Petty Cash"
   - Account Type: "Asset"
   - Account Sub-Type: "Cash on Hand"
   - Opening Balance: 1000.00
   - As of Date: Current date
4. Test **Edit Account**: Change opening balance
5. Test **Deactivate Account**: Toggle is_active

#### **Customers**
1. Navigate to `/customers`
2. Verify 3 sample customers exist
3. Test **Create Customer**:
   - Display Name: "Test Customer"
   - Email: "test@example.com"
   - Phone: "555-1234"
   - Opening Balance: 500.00
   - As of Date: Current date
4. Test **Edit Customer**
5. Test **View Ledger** (if implemented)

#### **Vendors**
1. Navigate to `/vendors`
2. Verify 3 sample vendors exist
3. Test **Create Vendor**:
   - Company Name: "Test Supplier Ltd"
   - Display Name: "Test Supplier"
   - Email: "supplier@example.com"
   - Opening Balance: 2000.00
4. Test **Edit Vendor**
5. Test **View Transactions**

#### **Invoices**
1. Navigate to `/invoices`
2. Test **Create Invoice**:
   - Select Customer
   - Add Line Item: Select product, enter quantity
   - Verify subtotal calculation
   - Verify tax calculation (if enabled)
   - Verify grand total
3. Test **View Invoice**
4. Test **Payment Receipts** (if implemented)

#### **Bills**
1. Navigate to `/bills`
2. Test **Create Bill**:
   - Select Vendor
   - Add items
   - Enter amounts
3. Test **Record Payment**

#### **Journal Entries**
1. Navigate to `/journal-entries`
2. Test **Create Manual Entry**:
   - Add debit line: Select account, enter amount
   - Add credit line: Select account, enter amount
   - Verify total debits = total credits
   - Save entry
3. Verify entry appears in list

---

### ✅ **3. Station Infrastructure Testing**

#### **Stations**
1. Navigate to `/stations`
2. Verify 1 sample station exists (STN-0001)
3. Test **Create Station**:
   - Station Name: "Test Station 2"
   - Address: "456 Test St"
   - Status: Active
4. Verify auto-generated station code (STN-0002)

#### **Tanks**
1. Navigate to `/tanks`
2. Verify 2 sample tanks (TANK-0001, TANK-0002)
3. Test **Create Tank**:
   - Select Station
   - Select Product (Diesel or Petrol)
   - Tank Name: "Diesel Tank 2"
   - Capacity: 10000
   - Current Stock: 5000
   - Reorder Level: 2000
4. Verify auto-generated tank number (TANK-0003)
5. Check **Current Stock** display

#### **Islands**
1. Navigate to `/islands`
2. Verify 2 sample islands (IL-0001, IL-0002)
3. Test **Create Island**:
   - Select Station
   - Island Name: "Island 3"
4. Verify auto-generated code (IL-0003)

#### **Dispensers**
1. Navigate to `/dispensers`
2. Verify 4 sample dispensers (DSP-0001 to DSP-0004)
3. Test **Create Dispenser**:
   - Select Island
   - Dispenser Name: "Pump 5"
   - Model: "Gilbarco"
4. Verify auto-generated code (DSP-0005)

#### **Meters**
1. Navigate to `/meters`
2. Verify 4 sample meters (MTR-0001 to MTR-0004)
3. Test **Create Meter**:
   - Select Dispenser
   - Meter Name: "Meter 5"
   - Current Reading: 0.00
4. Test **Reset Meter**:
   - Enter reason: "Maintenance"
   - Verify reset count increments
   - Verify last reset date updates
5. Test **Adjust Meter** (for vapourization):
   - Enter adjustment amount
   - Enter reason: "Vapourization loss"

#### **Nozzles**
1. Navigate to `/nozzles`
2. Verify 8 sample nozzles (NOZ-0001 to NOZ-0008)
3. Test **Create Nozzle**:
   - Select Meter
   - Select Product (linked to tank)
   - Nozzle Name: "Nozzle 9"
4. Verify product is correctly mapped
5. Verify auto-generated code (NOZ-0009)

---

### ✅ **4. Shift Management Testing**

#### **Shift Templates**
1. Navigate to `/shift-management`
2. Verify 3 templates: Morning (06:00-14:00), Evening (14:00-22:00), Night (22:00-06:00)
3. Test **Create Template**:
   - Name: "Afternoon"
   - Start Time: "12:00"
   - End Time: "20:00"
4. Test **Edit Template**
5. Test **Deactivate Template**

#### **Daily Shifts**
1. Test **Create Daily Shift**:
   - Select Template
   - Select Station
   - Select Date (today)
2. Verify shift status: SCHEDULED
3. Test **Activate Shift** (if implemented)

#### **Shift Sessions** (Critical for POS)
1. Test **Open Shift Session** (as Cashier):
   - Select Shift
   - Enter Opening Cash: 500.00
   - Confirm
2. Verify session status: OPEN
3. **Process some sales** (see POS testing below)
4. Test **Close Shift Session**:
   - Enter Closing Cash Counted: (amount)
   - System calculates expected cash
   - System calculates variance
   - Optional: Record dip reading
5. Verify variance calculation
6. Verify session status: CLOSED

#### **Business Rule Validation**
- ❌ Try to process sale without active shift (should fail)
- ❌ Try to open two sessions for same cashier (should fail)
- ✅ Admin force-close session

---

### ✅ **5. POS System Testing** (Critical)

#### **Nozzle-Based Sale Flow**
1. **Prerequisite**: Have an active shift session
2. Navigate to POS/Cashier page (if separate) or Nozzles
3. Test **Create Sale**:
   - **Step 1**: Select Nozzle (e.g., NOZ-0001)
   - **Step 2**: Verify product auto-populates (e.g., Diesel)
   - **Step 3**: Enter Quantity: 50.00 liters
   - **Step 4**: System calculates Amount (50 × price)
   - **Step 5**: Select Customer (optional)
   - **Step 6**: Select Payment Method (Cash/Card/Account)
   - **Step 7**: Review invoice preview (right sidebar)
   - **Step 8**: Confirm sale

4. **Verify Real-Time Updates**:
   - ✅ Meter reading increased by 50.00
   - ✅ Tank stock decreased by 50.00
   - ✅ Invoice generated with number (INV-####)
   - ✅ Journal entry created (if auto-posting enabled)
   - ✅ Sale linked to shift session

5. Test **Multiple Payment Methods**:
   - Cash sale
   - Card sale
   - Account sale (customer)

6. Test **Negative Stock**:
   - Make a large sale that would reduce stock below zero
   - Verify system allows (configurable)
   - Check negative stock tracking

---

### ✅ **6. Tank Dip Reconciliation Testing** (Critical)

#### **Record Dip Reading**
1. Navigate to `/tank-dips`
2. Note current system stock for a tank (e.g., Tank-001: 8000L)
3. Test **Create Dip Reading**:
   - Select Tank: TANK-0001
   - Enter Measured Quantity: 8050.00 (GAIN scenario)
   - System Stock: 8000.00 (auto-populated)
   - Variance: +50.00 (calculated)
   - Variance Type: GAIN
   - Enter Notes: "Physical measurement"
4. Submit dip reading

5. **Verify Automatic Adjustments**:
   - ✅ Journal entry created:
     - Dr. Inventory (Diesel) +50L × price
     - Cr. Gain on Stock Adjustment
   - ✅ Tank stock updated to 8050.00
   - ✅ Variance value calculated (50 × current price)

6. Test **LOSS Scenario**:
   - Enter Measured: 7950.00
   - System: 8050.00
   - Variance: -100.00 (LOSS)
   - Verify Loss journal entry
   - Verify stock decreased

#### **Negative Stock Recovery**
1. Create sales to bring tank to negative (if allowed)
2. Record purchase/refill to bring stock positive
3. Verify system:
   - Calculates gain on negative quantity
   - Creates gain journal entry
   - Updates stock correctly

---

### ✅ **7. Reporting Testing**

#### **Access Reports**
1. Navigate to `/reports`
2. Verify 12 report cards displayed
3. Test **Category Filters**:
   - Click "Financial" (5 reports)
   - Click "Operational" (5 reports)
   - Click "Analytical" (2 reports)
   - Click "All Reports" (12 reports)

#### **Test Financial Reports**
1. **Trial Balance**:
   - Click card
   - Verify all 36+ accounts listed
   - Verify Debit/Credit columns
   - Verify totals balance

2. **Balance Sheet**:
   - Select as-of-date
   - Click card
   - Verify Assets section
   - Verify Liabilities section
   - Verify Equity section
   - Check Assets = Liabilities + Equity

3. **Profit & Loss**:
   - Select date range (last 30 days)
   - Click card
   - Verify Income section
   - Verify Expenses section
   - Verify Net Income calculation

#### **Test Operational Reports**
1. **Daily Summary** (Master Report):
   - Select today's date
   - Click card
   - Verify Sales section (transactions, liters, amount)
   - Verify Sales by Product breakdown
   - Verify Shifts section (active/closed)
   - Verify Tank Dips section (gain/loss)
   - Verify Tank Status (current levels)
   - Check Low Stock Alerts (<20%)

2. **Shift Summary**:
   - Select date range (last 7 days)
   - Click card
   - Verify Summary totals
   - Check "By Cashier" breakdown
   - Review Session Details table
   - Verify variance calculations

3. **Sales by Nozzle**:
   - Select date range
   - Click card
   - Verify nozzle ranking by revenue
   - Check transactions per nozzle
   - Verify liters dispensed
   - Check average sale amount

#### **Test Analytical Reports**
1. **Tank Dip Variance**:
   - Select date range (last 30 days)
   - Click card
   - Verify total gain/loss quantities
   - Check "By Tank" summary cards
   - Review detailed dip readings table
   - Verify variance type badges (GAIN/LOSS)

2. **Meter Readings**:
   - Select date range
   - Click card
   - Verify current readings
   - Check reset dates
   - Review dispensing activity

#### **Test Export**
1. Generate any report
2. Click "Export" button
3. Verify JSON file downloads
4. Open file and verify data structure

---

### ✅ **8. HR & Payroll Testing**

#### **Employees**
1. Navigate to `/employees`
2. Test **Create Employee**:
   - Full Name: "Test Employee"
   - Email: "emp@test.com"
   - Department: "Operations"
   - Salary: 3000.00
   - Hire Date: Current date
3. Verify auto-generated employee number (EMP-####)

#### **Payroll**
1. Navigate to `/payroll`
2. Test **Create Payroll Run**:
   - Select Employee
   - Pay Period: Month
   - Gross Salary: 3000.00
   - Add Deductions (if any)
   - Calculate Net Pay
3. Verify journal entry creation (if auto-posting)

---

### ✅ **9. Integration Testing**

#### **End-to-End Sale Flow**
1. **Setup**:
   - Admin creates station infrastructure
   - Admin creates shift template
   - Admin creates daily shift
   - Cashier logs in

2. **Cashier Opens Shift**:
   - Navigate to shift management
   - Open session with opening cash: 500.00

3. **Process Sales**:
   - Sale 1: NOZ-0001, 30L, Cash
   - Sale 2: NOZ-0003, 45L, Card
   - Sale 3: NOZ-0002, 60L, Customer Account

4. **Record Dip** (Accountant):
   - Login as accountant
   - Navigate to tank dips
   - Record dip for TANK-0001
   - Enter measured quantity
   - Verify adjustment

5. **Close Shift** (Cashier):
   - Count cash: 500 + (cash sales) = expected
   - Enter counted amount
   - System calculates variance
   - Close session

6. **Generate Reports** (Admin/Accountant):
   - Daily Summary for today
   - Shift Summary for cashier
   - Tank Dip Variance
   - Sales by Nozzle

7. **Verify Accounting**:
   - Check journal entries created
   - Run Trial Balance
   - Run Profit & Loss
   - Verify all transactions posted correctly

---

### ✅ **10. Performance Testing**

#### **Load Testing** (Optional)
1. Create 100+ customers
2. Create 100+ sales
3. Generate large reports
4. Verify page load times
5. Check database query performance

#### **Concurrent Users** (Optional)
1. Open multiple browser windows
2. Login with different users
3. Perform simultaneous operations
4. Verify no conflicts

---

### ✅ **11. Error Handling Testing**

#### **Validation Errors**
- ❌ Try creating account with negative opening balance
- ❌ Try creating sale with 0 quantity
- ❌ Try closing shift without counting cash
- ❌ Try creating journal entry with unbalanced debits/credits

#### **Business Rule Violations**
- ❌ Try processing sale without active shift
- ❌ Try deleting tank with stock
- ❌ Try deleting product linked to tank
- ❌ Try opening two sessions for same cashier

#### **Authorization Errors**
- ❌ Cashier tries to access financial reports
- ❌ Accountant tries to delete users
- ❌ Unauthenticated user tries to access any page

---

## 🎯 **Critical Success Criteria**

### **Must Work Perfectly**:
1. ✅ Login/Logout flow
2. ✅ Role-based access control
3. ✅ Nozzle-based POS with real-time updates
4. ✅ Shift management (open/close)
5. ✅ Tank dip reconciliation with auto journal entries
6. ✅ Real-time stock updates
7. ✅ Real-time meter updates
8. ✅ Journal entry auto-creation
9. ✅ Reports generation
10. ✅ Auto-numbering for all entities

### **Should Work Well**:
1. ✅ Customer/Vendor management
2. ✅ Invoice/Bill creation
3. ✅ Payment processing
4. ✅ Employee/Payroll
5. ✅ Chart of accounts management
6. ✅ Bank account management
7. ✅ Tax management

### **Nice to Have**:
1. PDF export
2. Email notifications
3. Advanced filtering
4. Dashboard widgets
5. Chart visualizations

---

## 🐛 **Known Issues / Future Enhancements**

### **To Implement**:
- [ ] PDF report export
- [ ] Email integration
- [ ] WebSocket for real-time updates
- [ ] Advanced search/filtering
- [ ] Dashboard charts
- [ ] Pagination for large lists
- [ ] Receipt printing
- [ ] Barcode scanning

### **To Optimize**:
- [ ] Database indexes for large datasets
- [ ] Query optimization
- [ ] Frontend caching
- [ ] Image optimization
- [ ] Code splitting

---

## ✅ **Testing Status**

Update this as you test:

- [ ] Authentication ✅
- [ ] Chart of Accounts ✅
- [ ] Customers ✅
- [ ] Vendors ✅
- [ ] Invoices
- [ ] Bills
- [ ] Payments
- [ ] Stations ✅
- [ ] Tanks ✅
- [ ] Islands ✅
- [ ] Dispensers ✅
- [ ] Meters ✅
- [ ] Nozzles ✅
- [ ] Shift Management
- [ ] POS Sales
- [ ] Tank Dips
- [ ] Reports
- [ ] Employees
- [ ] Payroll

---

## 🎉 **Ready for Testing!**

Your complete FSMS system is now ready for comprehensive testing. Start with the **Critical Success Criteria** items first, then work through the full checklist.

**Access your system:**
- 🌐 Frontend: http://localhost:3000
- 📚 API Docs: http://localhost:8000/api/docs
- 👤 Login: `admin` / `admin123`

---

**Happy Testing!** 🚀✨














