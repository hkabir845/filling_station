'use client'

import { useState, useEffect } from 'react'
import { useRouter, useSearchParams } from 'next/navigation'
import Sidebar from '@/components/Sidebar'
import { Plus, Edit, Trash2, Search, Gauge, RotateCcw, Settings } from 'lucide-react'
import { useToast } from '@/components/Toast'

interface Meter {
  id: number
  meter_number: string
  meter_name: string
  dispenser_id: number
  dispenser_name?: string
  island_name?: string
  station_name?: string
  current_reading: number
  last_reset_date: string | null
  reset_count: number
  nozzle_count?: number
  is_active: boolean
}

interface Dispenser {
  id: number
  dispenser_code: string
  dispenser_name: string
  island_name?: string
}

export default function MetersPage() {
  const router = useRouter()
  const searchParams = useSearchParams()
  const toast = useToast()
  const [meters, setMeters] = useState<Meter[]>([])
  const [dispensers, setDispensers] = useState<Dispenser[]>([])
  const [loading, setLoading] = useState(true)
  const [searchTerm, setSearchTerm] = useState('')
  const [showModal, setShowModal] = useState(false)
  const [showResetModal, setShowResetModal] = useState(false)
  const [selectedMeter, setSelectedMeter] = useState<Meter | null>(null)
  const [selectedDispenser, setSelectedDispenser] = useState<string>('')
  const [formData, setFormData] = useState({
    meter_name: '',
    dispenser_id: 0,
    current_reading: 0
  })
  const [resetData, setResetData] = useState({
    reason: ''
  })

  useEffect(() => {
    const token = localStorage.getItem('access_token')
    if (!token) {
      router.push('/login')
      return
    }
    
    const dispenserId = searchParams?.get('dispenser')
    if (dispenserId) {
      setSelectedDispenser(dispenserId)
    }
    
    fetchData()
  }, [router, searchParams])

  const fetchData = async () => {
    try {
      const token = localStorage.getItem('access_token')
      
      const metersResponse = await fetch('http://localhost:8000/api/meters/', {
        headers: { Authorization: `Bearer ${token}` }
      })
      
      const dispensersResponse = await fetch('http://localhost:8000/api/dispensers/', {
        headers: { Authorization: `Bearer ${token}` }
      })

      if (metersResponse.ok) {
        const data = await metersResponse.json()
        setMeters(data)
      } else {
        toast.error('Failed to load meters')
      }
      
      if (dispensersResponse.ok) {
        setDispensers(await dispensersResponse.json())
      }
      
    } catch (error) {
      console.error('Error fetching data:', error)
      toast.error('Error connecting to server')
    } finally {
      setLoading(false)
    }
  }

  const handleCreate = async (e: React.FormEvent) => {
    e.preventDefault()
    
    if (formData.dispenser_id === 0) {
      toast.error('Please select a dispenser')
      return
    }
    
    try {
      const token = localStorage.getItem('access_token')
      const response = await fetch('http://localhost:8000/api/meters/', {
        method: 'POST',
        headers: {
          Authorization: `Bearer ${token}`,
          'Content-Type': 'application/json'
        },
        body: JSON.stringify(formData)
      })
      
      if (response.ok) {
        toast.success('Meter created successfully!')
        setShowModal(false)
        fetchData()
        setFormData({
          meter_name: '',
          dispenser_id: 0,
          current_reading: 0
        })
      } else {
        const error = await response.json()
        toast.error(error.detail || 'Failed to create meter')
      }
    } catch (error) {
      console.error('Error creating meter:', error)
      toast.error('Error connecting to server')
    }
  }

  const handleResetMeter = async (e: React.FormEvent) => {
    e.preventDefault()
    
    if (!selectedMeter) return
    
    try {
      const token = localStorage.getItem('access_token')
      const response = await fetch(`http://localhost:8000/api/meters/${selectedMeter.id}/reset`, {
        method: 'POST',
        headers: {
          Authorization: `Bearer ${token}`,
          'Content-Type': 'application/json'
        },
        body: JSON.stringify(resetData)
      })
      
      if (response.ok) {
        toast.success('Meter reset successfully!')
        setShowResetModal(false)
        setSelectedMeter(null)
        fetchData()
        setResetData({ reason: '' })
      } else {
        const error = await response.json()
        toast.error(error.detail || 'Failed to reset meter')
      }
    } catch (error) {
      console.error('Error resetting meter:', error)
      toast.error('Error connecting to server')
    }
  }

  const filteredMeters = meters.filter(meter => {
    const matchesSearch = meter.meter_name.toLowerCase().includes(searchTerm.toLowerCase()) ||
                         meter.meter_number.toLowerCase().includes(searchTerm.toLowerCase())
    const matchesDispenser = !selectedDispenser || meter.dispenser_id.toString() === selectedDispenser
    return matchesSearch && matchesDispenser
  })

  return (
    <div className="flex h-screen bg-gray-100">
      <Sidebar />
      <div className="flex-1 overflow-auto p-8">
        <div className="mb-6">
          <h1 className="text-3xl font-bold text-gray-900">Meters</h1>
          <p className="text-gray-600 mt-1">Manage fuel meters and readings</p>
        </div>

        <div className="flex items-center justify-between mb-6">
          <div className="flex items-center space-x-4 flex-1">
            <div className="relative flex-1 max-w-md">
              <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 text-gray-400 h-5 w-5" />
              <input
                type="text"
                placeholder="Search meters..."
                value={searchTerm}
                onChange={(e) => setSearchTerm(e.target.value)}
                className="w-full pl-10 pr-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500"
              />
            </div>
            
            <select
              value={selectedDispenser}
              onChange={(e) => setSelectedDispenser(e.target.value)}
              className="px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500"
            >
              <option value="">All Dispensers</option>
              {dispensers.map((dispenser) => (
                <option key={dispenser.id} value={dispenser.id}>
                  {dispenser.dispenser_name}
                </option>
              ))}
            </select>
          </div>
          
          <button
            onClick={() => setShowModal(true)}
            className="ml-4 flex items-center space-x-2 px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700"
          >
            <Plus className="h-5 w-5" />
            <span>Add Meter</span>
          </button>
        </div>

        {loading ? (
          <div className="flex justify-center items-center h-64">
            <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600"></div>
          </div>
        ) : filteredMeters.length === 0 ? (
          <div className="bg-white rounded-lg shadow p-12 text-center">
            <Gauge className="h-16 w-16 text-gray-300 mx-auto mb-4" />
            <h3 className="text-lg font-medium text-gray-900 mb-2">No meters found</h3>
            <p className="text-gray-600 mb-4">Get started by creating your first fuel meter</p>
            <button
              onClick={() => setShowModal(true)}
              className="inline-flex items-center space-x-2 px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700"
            >
              <Plus className="h-5 w-5" />
              <span>Add Meter</span>
            </button>
          </div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {filteredMeters.map((meter) => (
              <div key={meter.id} className="bg-white rounded-lg shadow hover:shadow-lg transition-shadow p-6">
                <div className="flex items-start justify-between mb-4">
                  <div className="flex items-center space-x-3">
                    <div className="p-3 bg-indigo-100 rounded-lg">
                      <Gauge className="h-6 w-6 text-indigo-600" />
                    </div>
                    <div>
                      <h3 className="font-bold text-lg text-gray-900">{meter.meter_name}</h3>
                      <p className="text-sm text-gray-500">{meter.meter_number}</p>
                    </div>
                  </div>
                  <span className={`px-2 py-1 rounded-full text-xs font-semibold ${
                    meter.is_active ? 'bg-green-100 text-green-800' : 'bg-red-100 text-red-800'
                  }`}>
                    {meter.is_active ? 'Active' : 'Inactive'}
                  </span>
                </div>
                
                <div className="space-y-3 mb-4">
                  <div>
                    <p className="text-xs text-gray-500 mb-1">Dispenser</p>
                    <p className="text-sm font-medium text-gray-900">{meter.dispenser_name || 'N/A'}</p>
                  </div>
                  
                  <div>
                    <p className="text-xs text-gray-500 mb-1">Island / Station</p>
                    <p className="text-sm text-gray-700">{meter.island_name} / {meter.station_name}</p>
                  </div>
                  
                  <div className="bg-blue-50 p-3 rounded-lg">
                    <p className="text-xs text-gray-600 mb-1">Current Reading</p>
                    <p className="text-2xl font-bold text-blue-900">
                      {Number(meter.current_reading || 0).toLocaleString()} L
                    </p>
                  </div>
                  
                  <div className="grid grid-cols-2 gap-2 pt-2 border-t">
                    <div>
                      <p className="text-xs text-gray-500">Reset Count</p>
                      <p className="text-lg font-bold text-gray-700">{meter.reset_count || 0}</p>
                    </div>
                    <div>
                      <p className="text-xs text-gray-500">Nozzles</p>
                      <p className="text-lg font-bold text-blue-600">{meter.nozzle_count || 0}</p>
                    </div>
                  </div>
                  
                  {meter.last_reset_date && (
                    <div className="text-xs text-gray-500">
                      Last reset: {new Date(meter.last_reset_date).toLocaleDateString()}
                    </div>
                  )}
                </div>

                <div className="flex items-center justify-between pt-4 border-t space-x-2">
                  <button
                    onClick={() => {
                      setSelectedMeter(meter)
                      setShowResetModal(true)
                    }}
                    className="flex-1 flex items-center justify-center space-x-1 px-3 py-2 bg-yellow-600 text-white rounded-lg hover:bg-yellow-700 text-sm"
                  >
                    <RotateCcw className="h-4 w-4" />
                    <span>Reset</span>
                  </button>
                  <button
                    onClick={() => router.push(`/nozzles?meter=${meter.id}`)}
                    className="flex-1 px-3 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 text-sm"
                  >
                    Nozzles
                  </button>
                  <button className="p-2 text-blue-600 hover:bg-blue-50 rounded">
                    <Edit className="h-4 w-4" />
                  </button>
                </div>
              </div>
            ))}
          </div>
        )}

        {/* Create Modal */}
        {showModal && (
          <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
            <div className="bg-white rounded-lg p-8 max-w-2xl w-full">
              <h2 className="text-2xl font-bold mb-6">Add New Meter</h2>
              <form onSubmit={handleCreate}>
                <div className="space-y-4">
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      Meter Name *
                    </label>
                    <input
                      type="text"
                      required
                      value={formData.meter_name}
                      onChange={(e) => setFormData({ ...formData, meter_name: e.target.value })}
                      className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500"
                      placeholder="e.g., Meter 1, Main Meter"
                    />
                  </div>
                  
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      Dispenser *
                    </label>
                    <select
                      required
                      value={formData.dispenser_id}
                      onChange={(e) => setFormData({ ...formData, dispenser_id: parseInt(e.target.value) })}
                      className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500"
                    >
                      <option value={0}>Select Dispenser</option>
                      {dispensers.map((dispenser) => (
                        <option key={dispenser.id} value={dispenser.id}>
                          {dispenser.dispenser_name} ({dispenser.island_name})
                        </option>
                      ))}
                    </select>
                  </div>
                  
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      Initial Reading (Liters)
                    </label>
                    <input
                      type="number"
                      step="0.01"
                      min="0"
                      value={formData.current_reading}
                      onChange={(e) => setFormData({ ...formData, current_reading: parseFloat(e.target.value) })}
                      className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500"
                    />
                  </div>
                </div>
                
                <div className="flex justify-end space-x-3 mt-6">
                  <button
                    type="button"
                    onClick={() => setShowModal(false)}
                    className="px-4 py-2 border border-gray-300 rounded-lg hover:bg-gray-50"
                  >
                    Cancel
                  </button>
                  <button
                    type="submit"
                    className="px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700"
                  >
                    Create Meter
                  </button>
                </div>
              </form>
            </div>
          </div>
        )}

        {/* Reset Modal */}
        {showResetModal && selectedMeter && (
          <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
            <div className="bg-white rounded-lg p-8 max-w-md w-full">
              <h2 className="text-2xl font-bold mb-6 text-yellow-600">Reset Meter</h2>
              <div className="mb-4 p-4 bg-yellow-50 border border-yellow-200 rounded-lg">
                <p className="text-sm text-yellow-800">
                  <strong>Warning:</strong> Resetting the meter will set the current reading back to zero. This action will be logged for audit purposes.
                </p>
              </div>
              <form onSubmit={handleResetMeter}>
                <div className="space-y-4">
                  <div>
                    <p className="text-sm text-gray-600 mb-2">Meter: <strong>{selectedMeter.meter_name}</strong></p>
                    <p className="text-sm text-gray-600 mb-2">Current Reading: <strong>{Number(selectedMeter.current_reading).toLocaleString()} L</strong></p>
                  </div>
                  
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      Reason for Reset *
                    </label>
                    <textarea
                      required
                      value={resetData.reason}
                      onChange={(e) => setResetData({ reason: e.target.value })}
                      className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-yellow-500"
                      rows={3}
                      placeholder="e.g., Maintenance, Calibration, Equipment upgrade"
                    />
                  </div>
                </div>
                
                <div className="flex justify-end space-x-3 mt-6">
                  <button
                    type="button"
                    onClick={() => {
                      setShowResetModal(false)
                      setSelectedMeter(null)
                      setResetData({ reason: '' })
                    }}
                    className="px-4 py-2 border border-gray-300 rounded-lg hover:bg-gray-50"
                  >
                    Cancel
                  </button>
                  <button
                    type="submit"
                    className="px-4 py-2 bg-yellow-600 text-white rounded-lg hover:bg-yellow-700"
                  >
                    Reset Meter
                  </button>
                </div>
              </form>
            </div>
          </div>
        )}
      </div>
    </div>
  )
}



