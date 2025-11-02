'use client'

import { useState, useEffect } from 'react'
import { Droplet, TrendingUp, TrendingDown, Plus, AlertCircle } from 'lucide-react'
import Sidebar from '@/components/Sidebar'
import api from '@/lib/api'

interface Tank {
  id: number
  tank_number: string
  tank_name: string
  current_stock: number
  capacity: number
  product_id: number
}

interface Product {
  id: number
  name: string
  unit_price: number
}

interface TankDip {
  id: number
  tank_id: number
  measured_quantity: number
  system_quantity: number
  variance_quantity: number
  variance_value: number
  variance_type: string
  reading_date: string
  recorded_by: number
  notes: string | null
}

export default function TankDipsPage() {
  const [tanks, setTanks] = useState<Tank[]>([])
  const [products, setProducts] = useState<Product[]>([])
  const [dips, setDips] = useState<TankDip[]>([])
  const [showForm, setShowForm] = useState(false)
  const [loading, setLoading] = useState(true)

  // Form state
  const [selectedTank, setSelectedTank] = useState<number | null>(null)
  const [measuredQty, setMeasuredQty] = useState('')
  const [notes, setNotes] = useState('')

  useEffect(() => {
    loadData()
  }, [])

  const loadData = async () => {
    try {
      const [tanksRes, productsRes, dipsRes] = await Promise.all([
        api.get('/tanks'),
        api.get('/items'),
        api.get('/tank-dips')
      ])

      setTanks(tanksRes.data)
      setProducts(productsRes.data)
      setDips(dipsRes.data)
      setLoading(false)
    } catch (error) {
      console.error('Error loading data:', error)
      setLoading(false)
    }
  }

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()

    if (!selectedTank || !measuredQty) {
      alert('Please fill all required fields')
      return
    }

    try {
      const userStr = localStorage.getItem('user')
      const user = (userStr && userStr !== 'undefined' && userStr !== 'null') ? JSON.parse(userStr) : {}

      await api.post('/tank-dips', {
        tank_id: selectedTank,
        measured_quantity: parseFloat(measuredQty),
        recorded_by: user.id,
        notes: notes || null
      })

      alert('Tank dip recorded successfully!')
      setShowForm(false)
      setSelectedTank(null)
      setMeasuredQty('')
      setNotes('')
      loadData()
    } catch (error: any) {
      alert(error.response?.data?.detail || 'Error recording tank dip')
    }
  }

  const getProductName = (productId: number) => {
    const product = products.find(p => p.id === productId)
    return product?.name || 'Unknown'
  }

  const getFillPercentage = (tank: Tank) => {
    return ((tank.current_stock / tank.capacity) * 100).toFixed(1)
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
        <div className="flex justify-between items-center mb-6">
          <div>
            <h1 className="text-3xl font-bold text-gray-900">Tank Dip Readings</h1>
            <p className="text-gray-600">Stock Reconciliation & Gain/Loss Tracking</p>
          </div>
        <button
          onClick={() => setShowForm(!showForm)}
          className="bg-blue-600 text-white px-6 py-3 rounded-lg hover:bg-blue-700 flex items-center space-x-2"
        >
          <Plus className="h-5 w-5" />
          <span>Record Dip</span>
        </button>
      </div>

      {/* New Dip Form */}
      {showForm && (
        <div className="bg-blue-50 border-2 border-blue-500 rounded-lg p-6 mb-6">
          <h2 className="text-xl font-bold text-blue-900 mb-4">Record Tank Dip Reading</h2>
          <form onSubmit={handleSubmit}>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mb-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Tank *
                </label>
                <select
                  value={selectedTank || ''}
                  onChange={(e) => setSelectedTank(Number(e.target.value))}
                  className="w-full px-4 py-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
                  required
                >
                  <option value="">Select tank...</option>
                  {tanks.map((tank) => (
                    <option key={tank.id} value={tank.id}>
                      {tank.tank_name} - System: {Number(tank.current_stock).toFixed(2)}L
                    </option>
                  ))}
                </select>
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Measured Quantity (Liters) *
                </label>
                <input
                  type="number"
                  step="0.01"
                  value={measuredQty}
                  onChange={(e) => setMeasuredQty(e.target.value)}
                  className="w-full px-4 py-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
                  placeholder="0.00"
                  required
                />
              </div>
            </div>

            {selectedTank && measuredQty && (
              <div className="bg-white rounded-lg p-4 mb-4">
                <h3 className="font-bold text-gray-900 mb-2">Variance Preview</h3>
                {(() => {
                  const tank = tanks.find(t => t.id === selectedTank)
                  if (!tank) return null

                  const systemQty = tank.current_stock
                  const measured = parseFloat(measuredQty)
                  const variance = measured - systemQty
                  const product = products.find(p => p.id === tank.product_id)
                  const varianceValue = variance * (product?.unit_price || 0)

                  return (
                    <div className="grid grid-cols-3 gap-4 text-center">
                      <div>
                        <div className="text-sm text-gray-600">System Stock</div>
                        <div className="text-xl font-bold text-gray-900">
                          {systemQty.toFixed(2)} L
                        </div>
                      </div>
                      <div>
                        <div className="text-sm text-gray-600">Measured Stock</div>
                        <div className="text-xl font-bold text-blue-600">
                          {measured.toFixed(2)} L
                        </div>
                      </div>
                      <div>
                        <div className="text-sm text-gray-600">Variance</div>
                        <div className={`text-xl font-bold flex items-center justify-center ${
                          variance >= 0 ? 'text-green-600' : 'text-red-600'
                        }`}>
                          {variance >= 0 ? <TrendingUp className="h-5 w-5 mr-1" /> : <TrendingDown className="h-5 w-5 mr-1" />}
                          {Math.abs(variance).toFixed(2)} L
                        </div>
                        <div className={`text-sm ${variance >= 0 ? 'text-green-600' : 'text-red-600'}`}>
                          ${Math.abs(varianceValue).toFixed(2)} {variance >= 0 ? 'GAIN' : 'LOSS'}
                        </div>
                      </div>
                    </div>
                  )
                })()}
              </div>
            )}

            <div className="mb-4">
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Notes (Optional)
              </label>
              <textarea
                value={notes}
                onChange={(e) => setNotes(e.target.value)}
                rows={3}
                className="w-full px-4 py-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
                placeholder="Any observations..."
              />
            </div>

            <div className="flex space-x-3">
              <button
                type="submit"
                className="flex-1 bg-green-600 text-white px-6 py-3 rounded-lg hover:bg-green-700"
              >
                Record Dip
              </button>
              <button
                type="button"
                onClick={() => setShowForm(false)}
                className="px-6 py-3 border rounded-lg hover:bg-gray-50"
              >
                Cancel
              </button>
            </div>
          </form>
        </div>
      )}

      {/* Current Tank Status */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-6">
        {tanks.map((tank) => (
          <div key={tank.id} className="bg-white rounded-lg shadow p-6">
            <div className="flex items-start justify-between mb-3">
              <div>
                <h3 className="font-bold text-gray-900">{tank.tank_name}</h3>
                <p className="text-sm text-gray-600">{getProductName(tank.product_id)}</p>
              </div>
              <Droplet className={`h-6 w-6 ${
                Number(getFillPercentage(tank)) > 50 ? 'text-blue-500' :
                Number(getFillPercentage(tank)) > 20 ? 'text-yellow-500' : 'text-red-500'
              }`} />
            </div>
            <div className="mb-3">
              <div className="flex justify-between text-sm mb-1">
                <span className="text-gray-600">Fill Level</span>
                <span className="font-bold">{getFillPercentage(tank)}%</span>
              </div>
              <div className="w-full bg-gray-200 rounded-full h-2">
                <div
                  className={`h-2 rounded-full ${
                    Number(getFillPercentage(tank)) > 50 ? 'bg-blue-500' :
                    Number(getFillPercentage(tank)) > 20 ? 'bg-yellow-500' : 'bg-red-500'
                  }`}
                  style={{ width: `${getFillPercentage(tank)}%` }}
                />
              </div>
            </div>
            <div className="text-sm">
              <div className="flex justify-between mb-1">
                <span className="text-gray-600">Current:</span>
                <span className="font-medium">{Number(tank.current_stock).toFixed(2)} L</span>
              </div>
              <div className="flex justify-between">
                <span className="text-gray-600">Capacity:</span>
                <span className="font-medium">{Number(tank.capacity).toFixed(2)} L</span>
              </div>
            </div>
          </div>
        ))}
      </div>

      {/* Recent Dips */}
      <div className="bg-white rounded-lg shadow overflow-hidden">
        <div className="px-6 py-4 border-b">
          <h2 className="text-xl font-bold text-gray-900">Recent Dip Readings</h2>
        </div>
        <div className="overflow-x-auto">
          <table className="w-full">
            <thead className="bg-gray-50">
              <tr>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Date</th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Tank</th>
                <th className="px-6 py-3 text-right text-xs font-medium text-gray-500 uppercase">System</th>
                <th className="px-6 py-3 text-right text-xs font-medium text-gray-500 uppercase">Measured</th>
                <th className="px-6 py-3 text-right text-xs font-medium text-gray-500 uppercase">Variance</th>
                <th className="px-6 py-3 text-right text-xs font-medium text-gray-500 uppercase">Value</th>
                <th className="px-6 py-3 text-center text-xs font-medium text-gray-500 uppercase">Type</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-200">
              {dips.length === 0 ? (
                <tr>
                  <td colSpan={7} className="px-6 py-8 text-center text-gray-500">
                    <AlertCircle className="h-12 w-12 mx-auto mb-2 text-gray-400" />
                    <p>No dip readings recorded yet</p>
                    <p className="text-sm">Click "Record Dip" to add your first reading</p>
                  </td>
                </tr>
              ) : (
                dips.slice(0, 20).map((dip) => {
                  const tank = tanks.find(t => t.id === dip.tank_id)
                  return (
                    <tr key={dip.id} className="hover:bg-gray-50">
                      <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                        {new Date(dip.reading_date).toLocaleString()}
                      </td>
                      <td className="px-6 py-4 text-sm text-gray-900">
                        {tank?.tank_name || 'Unknown'}
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap text-sm text-right text-gray-600">
                        {Number(dip.system_quantity).toFixed(2)} L
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap text-sm text-right font-medium text-blue-600">
                        {Number(dip.measured_quantity).toFixed(2)} L
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap text-sm text-right">
                        <span className={`font-medium flex items-center justify-end ${
                          dip.variance_type === 'GAIN' ? 'text-green-600' : 'text-red-600'
                        }`}>
                          {dip.variance_type === 'GAIN' ? <TrendingUp className="h-4 w-4 mr-1" /> : <TrendingDown className="h-4 w-4 mr-1" />}
                          {Math.abs(Number(dip.variance_quantity)).toFixed(2)} L
                        </span>
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap text-sm text-right">
                        <span className={`font-medium ${
                          dip.variance_type === 'GAIN' ? 'text-green-600' : 'text-red-600'
                        }`}>
                          ${Math.abs(Number(dip.variance_value)).toFixed(2)}
                        </span>
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap text-center">
                        <span className={`px-3 py-1 rounded-full text-xs font-bold ${
                          dip.variance_type === 'GAIN'
                            ? 'bg-green-100 text-green-800'
                            : 'bg-red-100 text-red-800'
                        }`}>
                          {dip.variance_type}
                        </span>
                      </td>
                    </tr>
                  )
                })
              )}
            </tbody>
          </table>
        </div>
      </div>
      </div>
    </div>
  )
}

