'use client'

import { useState, useEffect } from 'react'
import { Clock, PlayCircle, StopCircle, DollarSign, Fuel, TrendingUp } from 'lucide-react'
import Sidebar from '@/components/Sidebar'
import api from '@/lib/api'

interface ShiftTemplate {
  id: number
  name: string
  start_time: string
  end_time: string
  is_cross_midnight: boolean
}

interface ShiftSession {
  id: number
  shift_id: number
  cashier_id: number
  station_id: number
  opened_at: string
  closed_at: string | null
  opening_cash: number
  closing_cash: number | null
  cash_variance: number | null
  total_sales: number
  total_cash_sales: number
  total_non_cash_sales: number
  total_liters: number
  session_status: string
}

export default function ShiftManagementPage() {
  const [activeSession, setActiveSession] = useState<ShiftSession | null>(null)
  const [templates, setTemplates] = useState<ShiftTemplate[]>([])
  const [recentSessions, setRecentSessions] = useState<ShiftSession[]>([])
  const [openingCash, setOpeningCash] = useState('0.00')
  const [closingCash, setClosingCash] = useState('0.00')
  const [closingNotes, setClosingNotes] = useState('')
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    loadData()
  }, [])

  const loadData = async () => {
    try {
      // Load shift templates
      const templatesRes = await api.get('/shifts/templates')
      setTemplates(templatesRes.data)

      // Check for active session
      // TODO: Implement endpoint to check cashier's active session
      
      setLoading(false)
    } catch (error) {
      console.error('Error loading shift data:', error)
      setLoading(false)
    }
  }

  const handleOpenShift = async () => {
    try {
      const userStr = localStorage.getItem('user')
      const user = (userStr && userStr !== 'undefined' && userStr !== 'null') ? JSON.parse(userStr) : {}
      
      const response = await api.post('/shifts/sessions/open', {
        shift_id: 1, // Default to first shift - should be dynamic
        cashier_id: user.id,
        station_id: 1, // Default station - should be selectable
        opening_cash: parseFloat(openingCash)
      })

      setActiveSession(response.data)
      alert('Shift opened successfully!')
      setOpeningCash('0.00')
    } catch (error: any) {
      alert(error.response?.data?.detail || 'Error opening shift')
    }
  }

  const handleCloseShift = async () => {
    if (!activeSession) return

    if (!confirm('Are you sure you want to close this shift?')) return

    try {
      const response = await api.post(`/shifts/sessions/${activeSession.id}/close`, {
        closing_cash: parseFloat(closingCash),
        notes: closingNotes
      })

      alert('Shift closed successfully!')
      setActiveSession(null)
      setClosingCash('0.00')
      setClosingNotes('')
      loadData()
    } catch (error: any) {
      alert(error.response?.data?.detail || 'Error closing shift')
    }
  }

  if (loading) {
    return (
      <div className="flex h-screen bg-gray-100">
        <Sidebar />
        <div className="flex-1 overflow-auto p-8">
          <div className="text-center">Loading...</div>
        </div>
      </div>
    )
  }

  return (
    <div className="flex h-screen bg-gray-100">
      <Sidebar />
      <div className="flex-1 overflow-auto p-8">
        <div className="mb-6">
          <h1 className="text-3xl font-bold text-gray-900">Shift Management</h1>
          <p className="text-gray-600">24-Hour Operation Support</p>
        </div>

      {/* Active Shift Status */}
      {activeSession ? (
        <div className="bg-green-50 border-2 border-green-500 rounded-lg p-6 mb-6">
          <div className="flex items-center justify-between mb-4">
            <div className="flex items-center space-x-3">
              <div className="bg-green-500 text-white p-3 rounded-full">
                <Clock className="h-6 w-6" />
              </div>
              <div>
                <h2 className="text-xl font-bold text-green-900">Shift Active</h2>
                <p className="text-green-700">
                  Opened: {new Date(activeSession.opened_at).toLocaleString()}
                </p>
              </div>
            </div>
            <div className="bg-green-500 text-white px-4 py-2 rounded-full font-bold animate-pulse">
              OPEN
            </div>
          </div>

          {/* Shift Statistics */}
          <div className="grid grid-cols-1 md:grid-cols-4 gap-4 mb-6">
            <div className="bg-white rounded-lg p-4 shadow">
              <div className="text-sm text-gray-600 mb-1">Total Sales</div>
              <div className="text-2xl font-bold text-gray-900">
                ${Number(activeSession.total_sales || 0).toFixed(2)}
              </div>
            </div>
            <div className="bg-white rounded-lg p-4 shadow">
              <div className="text-sm text-gray-600 mb-1">Cash Sales</div>
              <div className="text-2xl font-bold text-blue-600">
                ${Number(activeSession.total_cash_sales || 0).toFixed(2)}
              </div>
            </div>
            <div className="bg-white rounded-lg p-4 shadow">
              <div className="text-sm text-gray-600 mb-1">Non-Cash</div>
              <div className="text-2xl font-bold text-purple-600">
                ${Number(activeSession.total_non_cash_sales || 0).toFixed(2)}
              </div>
            </div>
            <div className="bg-white rounded-lg p-4 shadow">
              <div className="text-sm text-gray-600 mb-1">Total Liters</div>
              <div className="text-2xl font-bold text-orange-600">
                {Number(activeSession.total_liters || 0).toFixed(2)} L
              </div>
            </div>
          </div>

          {/* Close Shift Form */}
          <div className="bg-white rounded-lg p-6 shadow">
            <h3 className="text-lg font-bold text-gray-900 mb-4">Close Shift</h3>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Opening Cash
                </label>
                <div className="text-2xl font-bold text-gray-900">
                  ${Number(activeSession.opening_cash || 0).toFixed(2)}
                </div>
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Expected Cash
                </label>
                <div className="text-2xl font-bold text-blue-600">
                  ${(Number(activeSession.opening_cash || 0) + Number(activeSession.total_cash_sales || 0)).toFixed(2)}
                </div>
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Closing Cash (Counted) *
                </label>
                <input
                  type="number"
                  step="0.01"
                  value={closingCash}
                  onChange={(e) => setClosingCash(e.target.value)}
                  className="w-full px-4 py-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
                  placeholder="0.00"
                />
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Cash Variance
                </label>
                <div className={`text-2xl font-bold ${
                  (parseFloat(closingCash) - (Number(activeSession.opening_cash || 0) + Number(activeSession.total_cash_sales || 0))) >= 0
                    ? 'text-green-600'
                    : 'text-red-600'
                }`}>
                  ${(parseFloat(closingCash || '0') - (Number(activeSession.opening_cash || 0) + Number(activeSession.total_cash_sales || 0))).toFixed(2)}
                </div>
              </div>
            </div>
            <div className="mt-4">
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Notes (Optional)
              </label>
              <textarea
                value={closingNotes}
                onChange={(e) => setClosingNotes(e.target.value)}
                rows={3}
                className="w-full px-4 py-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
                placeholder="Any notes about the shift..."
              />
            </div>
            <button
              onClick={handleCloseShift}
              className="mt-4 w-full bg-red-600 text-white px-6 py-3 rounded-lg hover:bg-red-700 flex items-center justify-center space-x-2"
            >
              <StopCircle className="h-5 w-5" />
              <span>Close Shift</span>
            </button>
          </div>
        </div>
      ) : (
        /* Open Shift Form */
        <div className="bg-blue-50 border-2 border-blue-500 rounded-lg p-6 mb-6">
          <div className="flex items-center space-x-3 mb-4">
            <div className="bg-blue-500 text-white p-3 rounded-full">
              <PlayCircle className="h-6 w-6" />
            </div>
            <div>
              <h2 className="text-xl font-bold text-blue-900">Open New Shift</h2>
              <p className="text-blue-700">Start your shift session</p>
            </div>
          </div>

          <div className="bg-white rounded-lg p-6 shadow">
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mb-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Opening Cash *
                </label>
                <input
                  type="number"
                  step="0.01"
                  value={openingCash}
                  onChange={(e) => setOpeningCash(e.target.value)}
                  className="w-full px-4 py-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
                  placeholder="0.00"
                />
                <p className="text-xs text-gray-500 mt-1">
                  Cash in drawer at shift start
                </p>
              </div>
            </div>
            <button
              onClick={handleOpenShift}
              className="w-full bg-green-600 text-white px-6 py-3 rounded-lg hover:bg-green-700 flex items-center justify-center space-x-2"
            >
              <PlayCircle className="h-5 w-5" />
              <span>Open Shift</span>
            </button>
          </div>
        </div>
      )}

      {/* Shift Templates */}
      <div className="bg-white rounded-lg shadow p-6 mb-6">
        <h2 className="text-xl font-bold text-gray-900 mb-4">Shift Templates</h2>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          {templates.map((template) => (
            <div key={template.id} className="border rounded-lg p-4">
              <h3 className="font-bold text-gray-900 mb-2">{template.name}</h3>
              <div className="text-sm text-gray-600">
                <div className="flex items-center space-x-2 mb-1">
                  <Clock className="h-4 w-4" />
                  <span>{template.start_time} - {template.end_time}</span>
                </div>
                {template.is_cross_midnight && (
                  <div className="text-xs text-orange-600 mt-2">
                    * Crosses midnight
                  </div>
                )}
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* Quick Stats */}
      <div className="bg-white rounded-lg shadow p-6">
        <h2 className="text-xl font-bold text-gray-900 mb-4">Today's Overview</h2>
        <div className="text-center text-gray-500 py-8">
          <p>Shift history and reports will appear here</p>
        </div>
      </div>
      </div>
    </div>
  )
}

