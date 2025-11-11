'use client'

import { useState, useEffect } from 'react'
import Sidebar from '@/components/Sidebar'
import { 
  FileText, TrendingUp, DollarSign, Users, Package, 
  BarChart3, Calendar, Download, Filter, RefreshCw 
} from 'lucide-react'

type ReportType = 
  | 'trial-balance'
  | 'balance-sheet'
  | 'profit-loss'
  | 'customer-balances'
  | 'vendor-balances'
  | 'fuel-sales'
  | 'tank-inventory'
  | 'shift-summary'
  | 'tank-dip-variance'
  | 'meter-readings'
  | 'sales-by-nozzle'
  | 'daily-summary'

interface ReportCard {
  id: ReportType
  title: string
  description: string
  icon: React.ElementType
  category: 'financial' | 'operational' | 'analytical'
}

const reports: ReportCard[] = [
  // Financial Reports (QuickBooks-Style)
  {
    id: 'trial-balance',
    title: 'Trial Balance',
    description: 'All accounts with debits and credits',
    icon: BarChart3,
    category: 'financial'
  },
  {
    id: 'balance-sheet',
    title: 'Balance Sheet',
    description: 'Assets, Liabilities, and Equity',
    icon: FileText,
    category: 'financial'
  },
  {
    id: 'profit-loss',
    title: 'Profit & Loss (P&L)',
    description: 'Income and Expenses summary',
    icon: TrendingUp,
    category: 'financial'
  },
  {
    id: 'customer-balances',
    title: 'Customer Balances',
    description: 'Accounts Receivable aging',
    icon: Users,
    category: 'financial'
  },
  {
    id: 'vendor-balances',
    title: 'Vendor Balances',
    description: 'Accounts Payable summary',
    icon: Users,
    category: 'financial'
  },
  
  // Operational Reports (Filling Station)
  {
    id: 'daily-summary',
    title: 'Daily Summary',
    description: 'Complete daily operations overview',
    icon: Calendar,
    category: 'operational'
  },
  {
    id: 'shift-summary',
    title: 'Shift Summary',
    description: 'Cashier performance and cash reconciliation',
    icon: Users,
    category: 'operational'
  },
  {
    id: 'sales-by-nozzle',
    title: 'Sales by Nozzle',
    description: 'Nozzle performance and activity',
    icon: Package,
    category: 'operational'
  },
  {
    id: 'fuel-sales',
    title: 'Fuel Sales Analytics',
    description: 'Sales trends and volume analysis',
    icon: TrendingUp,
    category: 'operational'
  },
  {
    id: 'tank-inventory',
    title: 'Tank Inventory',
    description: 'Current stock levels by tank',
    icon: Package,
    category: 'operational'
  },
  
  // Analytical Reports
  {
    id: 'tank-dip-variance',
    title: 'Tank Dip Variance',
    description: 'Gain/Loss analysis from dip readings',
    icon: TrendingUp,
    category: 'analytical'
  },
  {
    id: 'meter-readings',
    title: 'Meter Readings',
    description: 'Meter activity and dispensing stats',
    icon: BarChart3,
    category: 'analytical'
  }
]

export default function ReportsPage() {
  const [selectedReport, setSelectedReport] = useState<ReportType | null>(null)
  const [reportData, setReportData] = useState<any>(null)
  const [loading, setLoading] = useState(false)
  const [userRole, setUserRole] = useState<string | null>(null)
  const [dateRange, setDateRange] = useState({
    startDate: new Date(Date.now() - 7 * 24 * 60 * 60 * 1000).toISOString().split('T')[0],
    endDate: new Date().toISOString().split('T')[0]
  })
  const [filterCategory, setFilterCategory] = useState<'all' | 'financial' | 'operational' | 'analytical'>('all')
  
  // Get user role from localStorage
  useEffect(() => {
    if (typeof window !== 'undefined') {
      const userStr = localStorage.getItem('user')
      if (userStr && userStr !== 'undefined' && userStr !== 'null') {
        try {
          const parsedUser = JSON.parse(userStr)
          if (parsedUser && typeof parsedUser === 'object') {
            setUserRole(parsedUser.role?.toLowerCase() || null)
          }
        } catch (error) {
          console.error('Error parsing user data:', error)
        }
      }
    }
  }, [])
  
  // Filter reports based on user role and category
  const getFilteredReports = () => {
    let roleFilteredReports = reports
    
    // First filter by role
    if (userRole === 'cashier') {
      // Cashiers see only: Sales and Stock reports
      roleFilteredReports = reports.filter(report => 
        report.id === 'fuel-sales' ||
        report.id === 'sales-by-nozzle' ||
        report.id === 'shift-summary' ||
        report.id === 'tank-inventory' ||
        report.id === 'daily-summary'
      )
    }
    
    // Then filter by category
    if (filterCategory === 'all') {
      return roleFilteredReports
    }
    return roleFilteredReports.filter(r => r.category === filterCategory)
  }
  
  const filteredReports = getFilteredReports()

  const fetchReport = async (reportId: ReportType) => {
    setLoading(true)
    try {
      const token = localStorage.getItem('access_token')
      const params = new URLSearchParams({
        start_date: dateRange.startDate,
        end_date: dateRange.endDate
      })

      const response = await fetch(
        `http://localhost:8000/api/reports/${reportId}?${params}`,
        {
          headers: {
            Authorization: `Bearer ${token}`,
            'Content-Type': 'application/json'
          }
        }
      )

      if (!response.ok) throw new Error('Failed to fetch report')

      const data = await response.json()
      setReportData(data)
      setSelectedReport(reportId)
    } catch (error) {
      console.error('Error fetching report:', error)
      alert('Failed to load report. Please try again.')
    } finally {
      setLoading(false)
    }
  }

  const downloadReport = () => {
    if (!reportData) return
    
    const dataStr = JSON.stringify(reportData, null, 2)
    const dataBlob = new Blob([dataStr], { type: 'application/json' })
    const url = URL.createObjectURL(dataBlob)
    const link = document.createElement('a')
    link.href = url
    link.download = `${selectedReport}_${dateRange.endDate}.json`
    link.click()
    URL.revokeObjectURL(url)
  }


  return (
    <div className="flex h-screen bg-gray-100">
      <Sidebar />
      <div className="flex-1 overflow-auto p-8">
        <div className="space-y-6">
          {/* Header */}
          <div className="flex items-center justify-between">
            <div>
              <h1 className="text-3xl font-bold text-gray-900">Reports</h1>
              <p className="text-gray-600 mt-1">Generate comprehensive business and operational reports</p>
            </div>
            <div className="flex items-center space-x-3">
              <input
                type="date"
                value={dateRange.startDate}
                onChange={(e) => setDateRange({ ...dateRange, startDate: e.target.value })}
                className="px-3 py-2 border rounded-lg text-sm"
              />
              <span className="text-gray-500">to</span>
              <input
                type="date"
                value={dateRange.endDate}
                onChange={(e) => setDateRange({ ...dateRange, endDate: e.target.value })}
                className="px-3 py-2 border rounded-lg text-sm"
              />
            </div>
          </div>

          {/* Category Filters - Hide for cashiers */}
          {userRole !== 'cashier' && (
            <div className="flex items-center space-x-2 bg-gray-100 p-2 rounded-lg w-fit">
              <button
                onClick={() => setFilterCategory('all')}
                className={`px-4 py-2 rounded-md text-sm font-medium transition-colors ${
                  filterCategory === 'all' 
                    ? 'bg-white text-blue-600 shadow-sm' 
                    : 'text-gray-600 hover:text-gray-900'
                }`}
              >
                All Reports
              </button>
              <button
                onClick={() => setFilterCategory('financial')}
                className={`px-4 py-2 rounded-md text-sm font-medium transition-colors ${
                  filterCategory === 'financial' 
                    ? 'bg-white text-blue-600 shadow-sm' 
                    : 'text-gray-600 hover:text-gray-900'
                }`}
              >
                Financial
              </button>
              <button
                onClick={() => setFilterCategory('operational')}
                className={`px-4 py-2 rounded-md text-sm font-medium transition-colors ${
                  filterCategory === 'operational' 
                    ? 'bg-white text-blue-600 shadow-sm' 
                    : 'text-gray-600 hover:text-gray-900'
                }`}
              >
                Operational
              </button>
              <button
                onClick={() => setFilterCategory('analytical')}
                className={`px-4 py-2 rounded-md text-sm font-medium transition-colors ${
                  filterCategory === 'analytical' 
                    ? 'bg-white text-blue-600 shadow-sm' 
                    : 'text-gray-600 hover:text-gray-900'
                }`}
              >
                Analytical
              </button>
            </div>
          )}

          <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
            {/* Report Cards */}
            <div className="lg:col-span-1 space-y-3">
              {filteredReports.map((report) => {
                const Icon = report.icon
                return (
                  <button
                    key={report.id}
                    onClick={() => fetchReport(report.id)}
                    disabled={loading}
                    className={`w-full text-left p-4 rounded-lg border-2 transition-all ${
                      selectedReport === report.id
                        ? 'border-blue-500 bg-blue-50'
                        : 'border-gray-200 bg-white hover:border-blue-300 hover:shadow-sm'
                    } ${loading ? 'opacity-50 cursor-not-allowed' : ''}`}
                  >
                    <div className="flex items-start space-x-3">
                      <div className={`p-2 rounded-lg ${
                        selectedReport === report.id ? 'bg-blue-100' : 'bg-gray-100'
                      }`}>
                        <Icon className={`h-5 w-5 ${
                          selectedReport === report.id ? 'text-blue-600' : 'text-gray-600'
                        }`} />
                      </div>
                      <div className="flex-1 min-w-0">
                        <h3 className="font-semibold text-gray-900">{report.title}</h3>
                        <p className="text-sm text-gray-500 mt-1">{report.description}</p>
                        <span className={`inline-block mt-2 text-xs px-2 py-1 rounded-full ${
                          report.category === 'financial' ? 'bg-green-100 text-green-700' :
                          report.category === 'operational' ? 'bg-blue-100 text-blue-700' :
                          'bg-purple-100 text-purple-700'
                        }`}>
                          {report.category.charAt(0).toUpperCase() + report.category.slice(1)}
                        </span>
                      </div>
                    </div>
                  </button>
                )
              })}
            </div>

            {/* Report Display */}
            <div className="lg:col-span-2">
              <div className="bg-white rounded-lg border border-gray-200 min-h-[600px]">
                {loading ? (
                  <div className="flex items-center justify-center h-[600px]">
                    <div className="text-center">
                      <RefreshCw className="h-12 w-12 text-blue-500 animate-spin mx-auto mb-4" />
                      <p className="text-gray-600">Loading report...</p>
                    </div>
                  </div>
                ) : selectedReport && reportData ? (
                  <div className="p-6">
                    {/* Report Header */}
                    <div className="flex items-center justify-between mb-6 pb-4 border-b">
                  <div>
                    <h2 className="text-2xl font-bold text-gray-900">
                      {reports.find(r => r.id === selectedReport)?.title}
                    </h2>
                    <p className="text-sm text-gray-500 mt-1">
                      Generated on {new Date().toLocaleDateString()}
                    </p>
                  </div>
                  <button
                    onClick={downloadReport}
                    className="flex items-center space-x-2 px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors"
                  >
                    <Download className="h-4 w-4" />
                    <span>Export</span>
                      </button>
                    </div>

                    {/* Report Content */}
                    <div className="space-y-6">
                      {/* Summary Section */}
                      {reportData.summary && (
                        <div>
                          <h3 className="text-lg font-semibold text-gray-900 mb-3">Summary</h3>
                          <div className="grid grid-cols-2 md:grid-cols-3 gap-4">
                            {Object.entries(reportData.summary).map(([key, value]) => (
                              <div key={key} className="bg-gray-50 p-4 rounded-lg">
                                <p className="text-xs text-gray-500 uppercase tracking-wide">
                                  {key.replace(/_/g, ' ')}
                                </p>
                                <p className="text-xl font-bold text-gray-900 mt-1">
                                  {typeof value === 'number' ? (
                                    key.includes('percentage') ? `${Number(value).toFixed(2)}%` :
                                    key.includes('amount') || key.includes('value') || key.includes('sales') || key.includes('expected') || key.includes('counted') ? 
                                      `$${Number(value).toFixed(2)}` :
                                    Number(value).toLocaleString()
                                  ) : String(value)}
                                </p>
                              </div>
                            ))}
                          </div>
                        </div>
                      )}

                      {/* Period Info */}
                      {reportData.period && (
                        <div className="bg-blue-50 border border-blue-200 p-4 rounded-lg">
                          <p className="text-sm text-blue-800">
                            <strong>Report Period:</strong> {reportData.period.start_date || 'N/A'} to {reportData.period.end_date || 'N/A'}
                          </p>
                        </div>
                      )}

                      {/* Table Data */}
                      {renderReportTable(selectedReport, reportData)}

                      {/* Alerts */}
                      {reportData.alerts && reportData.alerts.low_stock_tanks && reportData.alerts.low_stock_tanks.length > 0 && (
                        <div className="bg-red-50 border border-red-200 p-4 rounded-lg">
                          <h4 className="font-semibold text-red-800 mb-2">⚠️ Low Stock Alerts</h4>
                          <ul className="space-y-1">
                            {reportData.alerts.low_stock_tanks.map((tank: any, idx: number) => (
                              <li key={idx} className="text-sm text-red-700">
                                {tank.tank_name} ({tank.product}): {Number(tank.fill_percentage).toFixed(1)}% full
                              </li>
                            ))}
                          </ul>
                        </div>
                      )}
                    </div>
                  </div>
                ) : (
                  <div className="flex items-center justify-center h-[600px]">
                    <div className="text-center">
                      <FileText className="h-16 w-16 text-gray-300 mx-auto mb-4" />
                      <p className="text-gray-500 text-lg">Select a report to view</p>
                      <p className="text-gray-400 text-sm mt-2">
                        Choose from the report cards on the left
                      </p>
                    </div>
                  </div>
                )}
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}

function renderReportTable(reportType: ReportType, data: any) {
  // Trial Balance
  if (reportType === 'trial-balance' && Array.isArray(data)) {
    return (
      <div className="overflow-x-auto">
        <table className="min-w-full divide-y divide-gray-200">
          <thead className="bg-gray-50">
            <tr>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Account Code</th>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Account Name</th>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Type</th>
              <th className="px-6 py-3 text-right text-xs font-medium text-gray-500 uppercase">Debit</th>
              <th className="px-6 py-3 text-right text-xs font-medium text-gray-500 uppercase">Credit</th>
              <th className="px-6 py-3 text-right text-xs font-medium text-gray-500 uppercase">Balance</th>
            </tr>
          </thead>
          <tbody className="bg-white divide-y divide-gray-200">
            {data.map((account: any, idx: number) => (
              <tr key={idx}>
                <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">{account.account_code}</td>
                <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">{account.account_name}</td>
                <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">{account.account_type}</td>
                <td className="px-6 py-4 whitespace-nowrap text-sm text-right text-gray-900">
                  ${Number(account.debit || 0).toFixed(2)}
                </td>
                <td className="px-6 py-4 whitespace-nowrap text-sm text-right text-gray-900">
                  ${Number(account.credit || 0).toFixed(2)}
                </td>
                <td className="px-6 py-4 whitespace-nowrap text-sm text-right font-medium text-gray-900">
                  ${Number(account.balance || 0).toFixed(2)}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    )
  }

  // Shift Summary - Sessions
  if (reportType === 'shift-summary' && data.sessions) {
    return (
      <div className="space-y-6">
        {/* Cashier Summary */}
        {data.by_cashier && (
          <div>
            <h4 className="font-semibold text-gray-900 mb-3">By Cashier</h4>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              {Object.entries(data.by_cashier).map(([cashier, stats]: [string, any]) => (
                <div key={cashier} className="border rounded-lg p-4">
                  <h5 className="font-medium text-gray-900">{cashier}</h5>
                  <div className="mt-2 space-y-1 text-sm">
                    <p className="text-gray-600">Sessions: {stats.sessions}</p>
                    <p className="text-gray-600">Total Sales: ${Number(stats.total_sales || 0).toFixed(2)}</p>
                    <p className="text-gray-600">Total Liters: {Number(stats.total_liters || 0).toFixed(2)}L</p>
                    <p className={`font-medium ${stats.cash_variance >= 0 ? 'text-green-600' : 'text-red-600'}`}>
                      Variance: ${Number(stats.cash_variance || 0).toFixed(2)}
                    </p>
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}

        {/* Sessions Table */}
        <div>
          <h4 className="font-semibold text-gray-900 mb-3">Session Details</h4>
          <div className="overflow-x-auto">
            <table className="min-w-full divide-y divide-gray-200">
              <thead className="bg-gray-50">
                <tr>
                  <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">Cashier</th>
                  <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">Station</th>
                  <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">Opened</th>
                  <th className="px-4 py-3 text-right text-xs font-medium text-gray-500 uppercase">Sales</th>
                  <th className="px-4 py-3 text-right text-xs font-medium text-gray-500 uppercase">Variance</th>
                  <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">Status</th>
                </tr>
              </thead>
              <tbody className="bg-white divide-y divide-gray-200">
                {data.sessions.map((session: any) => (
                  <tr key={session.id}>
                    <td className="px-4 py-3 text-sm text-gray-900">{session.cashier_name}</td>
                    <td className="px-4 py-3 text-sm text-gray-600">{session.station_name}</td>
                    <td className="px-4 py-3 text-sm text-gray-600">
                      {new Date(session.opened_at).toLocaleString()}
                    </td>
                    <td className="px-4 py-3 text-sm text-right text-gray-900">
                      ${Number(session.total_sales || 0).toFixed(2)}
                    </td>
                    <td className={`px-4 py-3 text-sm text-right font-medium ${
                      session.variance >= 0 ? 'text-green-600' : 'text-red-600'
                    }`}>
                      ${Number(session.variance || 0).toFixed(2)}
                    </td>
                    <td className="px-4 py-3 text-sm">
                      <span className={`px-2 py-1 rounded-full text-xs ${
                        session.status === 'OPEN' ? 'bg-green-100 text-green-800' :
                        session.status === 'CLOSED' ? 'bg-gray-100 text-gray-800' :
                        'bg-yellow-100 text-yellow-800'
                      }`}>
                        {session.status}
                      </span>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      </div>
    )
  }

  // Tank Dip Variance
  if (reportType === 'tank-dip-variance' && data.dips) {
    return (
      <div className="space-y-6">
        {/* By Tank Summary */}
        {data.by_tank && (
          <div>
            <h4 className="font-semibold text-gray-900 mb-3">By Tank</h4>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              {Object.entries(data.by_tank).map(([tank, stats]: [string, any]) => (
                <div key={tank} className="border rounded-lg p-4">
                  <h5 className="font-medium text-gray-900">{tank}</h5>
                  <p className="text-sm text-gray-500">{stats.product}</p>
                  <div className="mt-2 space-y-1 text-sm">
                    <p className="text-green-600">Gain: {Number(stats.total_gain_qty || 0).toFixed(2)}L (${Number(stats.total_gain_value || 0).toFixed(2)})</p>
                    <p className="text-red-600">Loss: {Number(stats.total_loss_qty || 0).toFixed(2)}L (${Number(stats.total_loss_value || 0).toFixed(2)})</p>
                    <p className={`font-medium ${stats.net_variance_qty >= 0 ? 'text-green-600' : 'text-red-600'}`}>
                      Net: {Number(stats.net_variance_qty || 0).toFixed(2)}L (${Number(stats.net_variance_value || 0).toFixed(2)})
                    </p>
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}

        {/* Dips Table */}
        <div>
          <h4 className="font-semibold text-gray-900 mb-3">Dip Reading Details</h4>
          <div className="overflow-x-auto">
            <table className="min-w-full divide-y divide-gray-200">
              <thead className="bg-gray-50">
                <tr>
                  <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">Date</th>
                  <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">Tank</th>
                  <th className="px-4 py-3 text-right text-xs font-medium text-gray-500 uppercase">System</th>
                  <th className="px-4 py-3 text-right text-xs font-medium text-gray-500 uppercase">Measured</th>
                  <th className="px-4 py-3 text-right text-xs font-medium text-gray-500 uppercase">Variance</th>
                  <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">Type</th>
                </tr>
              </thead>
              <tbody className="bg-white divide-y divide-gray-200">
                {data.dips.map((dip: any) => (
                  <tr key={dip.id}>
                    <td className="px-4 py-3 text-sm text-gray-600">
                      {new Date(dip.reading_date).toLocaleDateString()}
                    </td>
                    <td className="px-4 py-3 text-sm text-gray-900">{dip.tank_name}</td>
                    <td className="px-4 py-3 text-sm text-right text-gray-600">
                      {Number(dip.system_quantity || 0).toFixed(2)}L
                    </td>
                    <td className="px-4 py-3 text-sm text-right text-gray-600">
                      {Number(dip.measured_quantity || 0).toFixed(2)}L
                    </td>
                    <td className={`px-4 py-3 text-sm text-right font-medium ${
                      dip.variance_type === 'GAIN' ? 'text-green-600' : 'text-red-600'
                    }`}>
                      {Number(dip.variance_quantity || 0).toFixed(2)}L
                    </td>
                    <td className="px-4 py-3 text-sm">
                      <span className={`px-2 py-1 rounded-full text-xs ${
                        dip.variance_type === 'GAIN' ? 'bg-green-100 text-green-800' : 'bg-red-100 text-red-800'
                      }`}>
                        {dip.variance_type}
                      </span>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      </div>
    )
  }

  // Default: JSON view for other reports
  return (
    <div className="bg-gray-50 p-4 rounded-lg overflow-auto max-h-96">
      <pre className="text-sm text-gray-700">
        {JSON.stringify(data, null, 2)}
      </pre>
    </div>
  )
}
