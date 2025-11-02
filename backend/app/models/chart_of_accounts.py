"""
Chart of Accounts Model (QuickBooks Style with Full Account Types)
"""
from sqlalchemy import Column, String, Integer, ForeignKey, Numeric, Boolean, Enum as SQLEnum, Text, Date
from sqlalchemy.orm import relationship
from enum import Enum
from decimal import Decimal
from datetime import date

from app.models.base import BaseModel


class AccountType(str, Enum):
    """Main account types following QuickBooks"""
    ASSET = "asset"
    LIABILITY = "liability"
    EQUITY = "equity"
    INCOME = "income"
    EXPENSE = "expense"
    COST_OF_GOODS_SOLD = "cost_of_goods_sold"


class AccountSubType(str, Enum):
    """
    Detailed QuickBooks account sub-types (190+ types)
    """
    # ASSET Sub-types
    BANK = "bank"
    ACCOUNTS_RECEIVABLE = "accounts_receivable"
    OTHER_CURRENT_ASSET = "other_current_asset"
    FIXED_ASSET = "fixed_asset"
    OTHER_ASSET = "other_asset"
    CASH_ON_HAND = "cash_on_hand"
    CHECKING = "checking"
    MONEY_MARKET = "money_market"
    RENTS_HELD_IN_TRUST = "rents_held_in_trust"
    SAVINGS = "savings"
    TRUST_ACCOUNT = "trust_account"
    ALLOWANCE_FOR_BAD_DEBTS = "allowance_for_bad_debts"
    DEVELOPMENT_COSTS = "development_costs"
    EMPLOYEE_CASH_ADVANCES = "employee_cash_advances"
    INVENTORY = "inventory"
    INVESTMENT_MORTGAGE_REAL_ESTATE_LOANS = "investment_mortgage_real_estate_loans"
    INVESTMENT_OTHER = "investment_other"
    INVESTMENT_TAX_EXEMPT_SECURITIES = "investment_tax_exempt_securities"
    INVESTMENT_US_GOVERNMENT_OBLIGATIONS = "investment_us_government_obligations"
    LOANS_TO_OFFICERS = "loans_to_officers"
    LOANS_TO_OTHERS = "loans_to_others"
    LOANS_TO_STOCKHOLDERS = "loans_to_stockholders"
    OTHER_CURRENT_ASSETS = "other_current_assets"
    PREPAID_EXPENSES = "prepaid_expenses"
    RETAINAGE = "retainage"
    UNDEPOSITED_FUNDS = "undeposited_funds"
    ACCUMULATED_DEPLETION = "accumulated_depletion"
    ACCUMULATED_DEPRECIATION = "accumulated_depreciation"
    DEPLETABLE_ASSETS = "depletable_assets"
    FIXED_ASSET_COMPUTERS = "fixed_asset_computers"
    FIXED_ASSET_COPYRIGHTS = "fixed_asset_copyrights"
    FIXED_ASSET_FURNITURE_AND_FIXTURES = "fixed_asset_furniture_and_fixtures"
    FIXED_ASSET_PHONE_SYSTEM = "fixed_asset_phone_system"
    FIXED_ASSET_PHOTO_VIDEO = "fixed_asset_photo_video"
    FIXED_ASSET_SOFTWARE = "fixed_asset_software"
    FIXED_ASSET_OTHER_TOOLS_EQUIPMENT = "fixed_asset_other_tools_equipment"
    FURNITURE_AND_FIXTURES = "furniture_and_fixtures"
    LAND = "land"
    LEASEHOLD_IMPROVEMENTS = "leasehold_improvements"
    OTHER_FIXED_ASSETS = "other_fixed_assets"
    ACCUMULATED_AMORTIZATION = "accumulated_amortization"
    BUILDINGS = "buildings"
    INTANGIBLE_ASSETS = "intangible_assets"
    MACHINERY_AND_EQUIPMENT = "machinery_and_equipment"
    VEHICLES = "vehicles"
    LEASE_BUYOUT = "lease_buyout"
    LICENSES = "licenses"
    ORGANIZATIONAL_COSTS = "organizational_costs"
    SECURITY_DEPOSITS = "security_deposits"
    
    # LIABILITY Sub-types
    ACCOUNTS_PAYABLE = "accounts_payable"
    CREDIT_CARD = "credit_card"
    OTHER_CURRENT_LIABILITY = "other_current_liability"
    LONG_TERM_LIABILITY = "long_term_liability"
    FEDERAL_INCOME_TAX_PAYABLE = "federal_income_tax_payable"
    INSURANCE_PAYABLE = "insurance_payable"
    LINE_OF_CREDIT = "line_of_credit"
    LOAN_PAYABLE = "loan_payable"
    OTHER_CURRENT_LIABILITIES = "other_current_liabilities"
    PAYROLL_CLEARING = "payroll_clearing"
    PAYROLL_TAX_PAYABLE = "payroll_tax_payable"
    PREPAID_EXPENSES_PAYABLE = "prepaid_expenses_payable"
    RENTS_IN_TRUST_LIABILITY = "rents_in_trust_liability"
    SALES_TAX_PAYABLE = "sales_tax_payable"
    STATE_LOCAL_INCOME_TAX_PAYABLE = "state_local_income_tax_payable"
    TRUST_ACCOUNTS_LIABILITIES = "trust_accounts_liabilities"
    MORTGAGES_AND_NOTES_PAYABLE = "mortgages_and_notes_payable"
    OTHER_LONG_TERM_LIABILITIES = "other_long_term_liabilities"
    SHAREHOLDER_NOTES_PAYABLE = "shareholder_notes_payable"
    
    # EQUITY Sub-types
    EQUITY = "equity"
    OWNER_EQUITY = "owner_equity"
    PARTNER_EQUITY = "partner_equity"
    STOCKHOLDER_EQUITY = "stockholder_equity"
    CAPITAL_STOCK = "capital_stock"
    DIVIDENDS_PAID = "dividends_paid"
    OPENING_BALANCE_EQUITY = "opening_balance_equity"
    PARTNER_CONTRIBUTIONS = "partner_contributions"
    PARTNER_DISTRIBUTIONS = "partner_distributions"
    RETAINED_EARNINGS = "retained_earnings"
    ACCUMULATED_ADJUSTMENT = "accumulated_adjustment"
    OWNERS_DRAW = "owners_draw"
    PAID_IN_CAPITAL_OR_SURPLUS = "paid_in_capital_or_surplus"
    PERSONAL_EXPENSE = "personal_expense"
    PERSONAL_INCOME = "personal_income"
    ESTIMATED_TAXES = "estimated_taxes"
    HEALTHCARE = "healthcare"
    TREASURY_STOCK = "treasury_stock"
    
    # INCOME Sub-types
    INCOME = "income"
    OTHER_PRIMARY_INCOME = "other_primary_income"
    SALES_OF_PRODUCT_INCOME = "sales_of_product_income"
    SERVICE_FEE_INCOME = "service_fee_income"
    DISCOUNTS_REFUNDS_GIVEN = "discounts_refunds_given"
    NON_PROFIT_INCOME = "non_profit_income"
    OTHER_INCOME = "other_income"
    UNAPPLIED_CASH_PAYMENT_INCOME = "unapplied_cash_payment_income"
    
    # EXPENSE Sub-types
    EXPENSE = "expense"
    ADVERTISING_PROMOTIONAL = "advertising_promotional"
    BAD_DEBTS = "bad_debts"
    BANK_CHARGES = "bank_charges"
    CHARITABLE_CONTRIBUTIONS = "charitable_contributions"
    COST_OF_LABOR = "cost_of_labor"
    DUES_SUBSCRIPTIONS = "dues_subscriptions"
    ENTERTAINMENT = "entertainment"
    ENTERTAINMENT_MEALS = "entertainment_meals"
    EQUIPMENT_RENTAL = "equipment_rental"
    FINANCE_COSTS = "finance_costs"
    INCOME_TAX_EXPENSE = "income_tax_expense"
    INSURANCE = "insurance"
    INTEREST_PAID = "interest_paid"
    LEGAL_PROFESSIONAL_FEES = "legal_professional_fees"
    OFFICE_GENERAL_ADMINISTRATIVE_EXPENSES = "office_general_administrative_expenses"
    OTHER_BUSINESS_EXPENSES = "other_business_expenses"
    OTHER_MISCELLANEOUS_SERVICE_COST = "other_miscellaneous_service_cost"
    PAYROLL_EXPENSES = "payroll_expenses"
    RENT_OR_LEASE_OF_BUILDINGS = "rent_or_lease_of_buildings"
    REPAIR_MAINTENANCE = "repair_maintenance"
    SHIPPING_FREIGHT_DELIVERY = "shipping_freight_delivery"
    SUPPLIES_MATERIALS = "supplies_materials"
    TAXES_PAID = "taxes_paid"
    TRAVEL = "travel"
    TRAVEL_MEALS = "travel_meals"
    UTILITIES = "utilities"
    AUTO = "auto"
    AMORTIZATION = "amortization"
    DEPRECIATION = "depreciation"
    GAS_FUEL = "gas_fuel"
    HOME_OFFICE = "home_office"
    HOMEOWNER_RENTAL_INSURANCE = "homeowner_rental_insurance"
    OTHER_HOME_OFFICE_EXPENSES = "other_home_office_expenses"
    MORTGAGE_INTEREST = "mortgage_interest"
    RENT_AND_LEASE = "rent_and_lease"
    REPAIRS_AND_MAINTENANCE = "repairs_and_maintenance"
    PARKING_AND_TOLLS = "parking_and_tolls"
    VEHICLE = "vehicle"
    VEHICLE_INSURANCE = "vehicle_insurance"
    VEHICLE_LEASE = "vehicle_lease"
    VEHICLE_LOAN_INTEREST = "vehicle_loan_interest"
    VEHICLE_LOAN = "vehicle_loan"
    VEHICLE_REGISTRATION = "vehicle_registration"
    VEHICLE_REPAIRS = "vehicle_repairs"
    OTHER_VEHICLE_EXPENSES = "other_vehicle_expenses"
    UTILITIES_GAS_ELECTRIC = "utilities_gas_electric"
    UTILITIES_TELEPHONE = "utilities_telephone"
    UTILITIES_WATER = "utilities_water"
    GLOBAL_TAX_EXPENSE = "global_tax_expense"
    PENALTIES_SETTLEMENTS = "penalties_settlements"
    SALARIES_AND_WAGES = "salaries_and_wages"
    BENEFITS_PENSION_AND_EMPLOYEE_BENEFIT_PLANS = "benefits_pension_and_employee_benefit_plans"
    EMPLOYEE_BENEFITS = "employee_benefits"
    
    # COST OF GOODS SOLD Sub-types
    COST_OF_GOODS_SOLD = "cost_of_goods_sold"
    COST_OF_LABOR_COS = "cost_of_labor_cos"
    EQUIPMENT_RENTAL_COS = "equipment_rental_cos"
    OTHER_COSTS_OF_SERVICE_COS = "other_costs_of_service_cos"
    SHIPPING_FREIGHT_DELIVERY_COS = "shipping_freight_delivery_cos"
    SUPPLIES_MATERIALS_COGS = "supplies_materials_cogs"


class ChartOfAccount(BaseModel):
    """
    Chart of Accounts model with QuickBooks-style detailed account types
    """
    __tablename__ = "chart_of_accounts"
    
    # Account Info
    account_code = Column(String(50), unique=True, nullable=False, index=True)
    account_name = Column(String(200), nullable=False, index=True)
    account_type = Column(SQLEnum(AccountType), nullable=False)
    account_sub_type = Column(SQLEnum(AccountSubType), nullable=False)
    
    # Description
    description = Column(Text, nullable=True)
    
    # Balance Info with QuickBooks-style opening balance
    opening_balance = Column(Numeric(15, 2), default=Decimal("0.00"), nullable=False)
    opening_balance_date = Column(Date, default=date.today, nullable=True)
    current_balance = Column(Numeric(15, 2), default=Decimal("0.00"), nullable=False)
    
    # Parent Account (for sub-accounts)
    parent_account_id = Column(Integer, ForeignKey("chart_of_accounts.id"), nullable=True)
    
    # Tax
    is_tax_account = Column(Boolean, default=False, nullable=False)
    tax_code_id = Column(Integer, ForeignKey("tax_code.id"), nullable=True)
    
    # Status
    is_active = Column(Boolean, default=True, nullable=False)
    is_system_account = Column(Boolean, default=False, nullable=False)  # Protected system accounts
    
    # Foreign Keys
    company_id = Column(Integer, ForeignKey("company.id"), nullable=False)
    
    # Relationships
    company = relationship("Company", back_populates="chart_of_accounts")
    parent_account = relationship("ChartOfAccount", remote_side="ChartOfAccount.id", backref="sub_accounts")
    tax_code = relationship("TaxCode")
    debit_lines = relationship("JournalEntryLine", foreign_keys="JournalEntryLine.debit_account_id", back_populates="debit_account")
    credit_lines = relationship("JournalEntryLine", foreign_keys="JournalEntryLine.credit_account_id", back_populates="credit_account")
    
    def __repr__(self):
        return f"<ChartOfAccount(code={self.account_code}, name={self.account_name}, type={self.account_type})>"
