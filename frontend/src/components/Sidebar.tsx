'use client'

import Link from 'next/link'
import { usePathname } from 'next/navigation'
import {
  LayoutDashboard,
  Users,
  Package,
  FileText,
  DollarSign,
  ShoppingCart,
  TrendingUp,
  Building2,
  Droplet,
  MapPin,
  Zap,
  Fuel,
  Gauge,
  Clock,
  BarChart3,
  Settings,
  LogOut,
  BookOpen,
  CreditCard,
  Receipt
} from 'lucide-react'

export default function Sidebar() {
  const pathname = usePathname()

  const menuItems = [
    { href: '/dashboard', icon: LayoutDashboard, label: 'Dashboard', section: 'main' },
    { href: '/cashier', icon: ShoppingCart, label: 'POS / Cashier', section: 'main' },
    
    // Station Management
    { href: '/stations', icon: Building2, label: 'Stations', section: 'station' },
    { href: '/tanks', icon: Droplet, label: 'Tanks', section: 'station' },
    { href: '/islands', icon: MapPin, label: 'Islands', section: 'station' },
    { href: '/dispensers', icon: Zap, label: 'Dispensers', section: 'station' },
    { href: '/nozzles', icon: Fuel, label: 'Nozzles', section: 'station' },
    { href: '/meters', icon: Gauge, label: 'Meters', section: 'station' },
    
    // Operations
    { href: '/shift-management', icon: Clock, label: 'Shift Management', section: 'operations' },
    { href: '/tank-dips', icon: Droplet, label: 'Tank Dips', section: 'operations' },
    
    // Accounting
    { href: '/chart-of-accounts', icon: BookOpen, label: 'Chart of Accounts', section: 'accounting' },
    { href: '/bank-accounts', icon: CreditCard, label: 'Bank Accounts', section: 'accounting' },
    { href: '/journal-entries', icon: Receipt, label: 'Journal Entries', section: 'accounting' },
    
    // Customers & Sales
    { href: '/customers', icon: Users, label: 'Customers', section: 'sales' },
    { href: '/vendors', icon: Users, label: 'Vendors', section: 'sales' },
    { href: '/invoices', icon: FileText, label: 'Invoices', section: 'sales' },
    { href: '/bills', icon: Receipt, label: 'Bills', section: 'sales' },
    { href: '/payments', icon: DollarSign, label: 'Payments', section: 'sales' },
    
    // Inventory & Products
    { href: '/items', icon: Package, label: 'Products', section: 'inventory' },
    { href: '/inventory', icon: Package, label: 'Inventory', section: 'inventory' },
    
    // HR & Payroll
    { href: '/employees', icon: Users, label: 'Employees', section: 'hr' },
    { href: '/payroll', icon: DollarSign, label: 'Payroll', section: 'hr' },
    
    // Management
    { href: '/company', icon: Building2, label: 'Company', section: 'management' },
    { href: '/users', icon: Users, label: 'Users', section: 'management' },
    { href: '/tax', icon: Receipt, label: 'Tax', section: 'management' },
    
    // Reports
    { href: '/reports', icon: BarChart3, label: 'Reports', section: 'reports' },
  ]

  const sections = [
    { id: 'main', label: 'Main' },
    { id: 'station', label: 'Station' },
    { id: 'operations', label: 'Operations' },
    { id: 'accounting', label: 'Accounting' },
    { id: 'sales', label: 'Sales' },
    { id: 'inventory', label: 'Inventory' },
    { id: 'hr', label: 'HR & Payroll' },
    { id: 'management', label: 'Management' },
    { id: 'reports', label: 'Reports' },
  ]

  const handleLogout = () => {
    localStorage.removeItem('access_token')
    localStorage.removeItem('refresh_token')
    localStorage.removeItem('user')
    window.location.href = '/login'
  }

  return (
    <aside className="w-64 bg-gray-900 text-white min-h-screen flex flex-col">
      {/* Header */}
      <div className="p-6 border-b border-gray-800">
        <h1 className="text-2xl font-bold text-blue-400">FSMS</h1>
        <p className="text-xs text-gray-400 mt-1">Filling Station ERP</p>
      </div>

      {/* Navigation */}
      <nav className="flex-1 overflow-y-auto p-4">
        {sections.map((section) => {
          const sectionItems = menuItems.filter(item => item.section === section.id)
          if (sectionItems.length === 0) return null

          return (
            <div key={section.id} className="mb-6">
              <h3 className="text-xs font-semibold text-gray-400 uppercase mb-2 px-3">
                {section.label}
              </h3>
              <div className="space-y-1">
                {sectionItems.map((item) => {
                  const Icon = item.icon
                  const isActive = pathname === item.href

                  return (
                    <Link
                      key={item.href}
                      href={item.href}
                      className={`flex items-center space-x-3 px-3 py-2 rounded-lg transition-colors ${
                        isActive
                          ? 'bg-blue-600 text-white'
                          : 'text-gray-300 hover:bg-gray-800 hover:text-white'
                      }`}
                    >
                      <Icon className="h-5 w-5" />
                      <span className="text-sm font-medium">{item.label}</span>
                    </Link>
                  )
                })}
              </div>
            </div>
          )
        })}
      </nav>

      {/* Footer */}
      <div className="p-4 border-t border-gray-800">
        <button
          onClick={handleLogout}
          className="flex items-center space-x-3 px-3 py-2 rounded-lg text-gray-300 hover:bg-gray-800 hover:text-white transition-colors w-full"
        >
          <LogOut className="h-5 w-5" />
          <span className="text-sm font-medium">Logout</span>
        </button>
      </div>
    </aside>
  )
}
