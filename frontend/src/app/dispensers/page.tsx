'use client'

import { useState, useEffect } from 'react'
import { useRouter, useSearchParams } from 'next/navigation'
import Sidebar from '@/components/Sidebar'
import { Plus, Edit, Trash2, Search, Zap } from 'lucide-react'
import { useToast } from '@/components/Toast'

interface Dispenser {
  id: number
  dispenser_code: string
  dispenser_name: string
  island_id: number
  island_name?: string
  station_name?: string
  model: string
  serial_number: string
  meter_count?: number
  is_active: boolean
}

interface Island {
  id: number
  island_code: string
  island_name: string
  station_name?: string
}

export default function DispensersPage() {
  const router = useRouter()
  const searchParams = useSearchParams()
  const toast = useToast()
  const [dispensers, setDispensers] = useState<Dispenser[]>([])
  const [islands, setIslands] = useState<Island[]>([])
  const [loading, setLoading] = useState(true)
  const [searchTerm, setSearchTerm] = useState('')
  const [showModal, setShowModal] = useState(false)
  const [selectedIsland, setSelectedIsland] = useState<string>('')
  const [formData, setFormData] = useState({
    dispenser_name: '',
    island_id: 0,
    model: '',
    serial_number: '',
    manufacturer: ''
  })

  useEffect(() => {
    const token = localStorage.getItem('access_token')
    if (!token) {
      router.push('/login')
      return
    }
    
    const islandId = searchParams?.get('island')
    if (islandId) {
      setSelectedIsland(islandId)
    }
    
    fetchData()
  }, [router, searchParams])

  const fetchData = async () => {
    try {
      const token = localStorage.getItem('access_token')
      
      const dispensersResponse = await fetch('http://localhost:8000/api/dispensers/', {
        headers: { Authorization: `Bearer ${token}` }
      })
      
      const islandsResponse = await fetch('http://localhost:8000/api/islands/', {
        headers: { Authorization: `Bearer ${token}` }
      })

      if (dispensersResponse.ok) {
        const data = await dispensersResponse.json()
        setDispensers(data)
      } else {
        toast.error('Failed to load dispensers')
      }
      
      if (islandsResponse.ok) {
        setIslands(await islandsResponse.json())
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
    
    if (formData.island_id === 0) {
      toast.error('Please select an island')
      return
    }
    
    try {
      const token = localStorage.getItem('access_token')
      const response = await fetch('http://localhost:8000/api/dispensers/', {
        method: 'POST',
        headers: {
          Authorization: `Bearer ${token}`,
          'Content-Type': 'application/json'
        },
        body: JSON.stringify(formData)
      })
      
      if (response.ok) {
        toast.success('Dispenser created successfully!')
        setShowModal(false)
        fetchData()
        setFormData({
          dispenser_name: '',
          island_id: 0,
          model: '',
          serial_number: '',
          manufacturer: ''
        })
      } else {
        const error = await response.json()
        toast.error(error.detail || 'Failed to create dispenser')
      }
    } catch (error) {
      console.error('Error creating dispenser:', error)
      toast.error('Error connecting to server')
    }
  }

  const filteredDispensers = dispensers.filter(dispenser => {
    const matchesSearch = dispenser.dispenser_name.toLowerCase().includes(searchTerm.toLowerCase()) ||
                         dispenser.dispenser_code.toLowerCase().includes(searchTerm.toLowerCase())
    const matchesIsland = !selectedIsland || dispenser.island_id.toString() === selectedIsland
    return matchesSearch && matchesIsland
  })

  return (
    <div className="flex h-screen bg-gray-100">
      <Sidebar />
      <div className="flex-1 overflow-auto p-8">
        <div className="mb-6">
          <h1 className="text-3xl font-bold text-gray-900">Dispensers</h1>
          <p className="text-gray-600 mt-1">Manage fuel dispensers and pumps</p>
        </div>

        <div className="flex items-center justify-between mb-6">
          <div className="flex items-center space-x-4 flex-1">
            <div className="relative flex-1 max-w-md">
              <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 text-gray-400 h-5 w-5" />
              <input
                type="text"
                placeholder="Search dispensers..."
                value={searchTerm}
                onChange={(e) => setSearchTerm(e.target.value)}
                className="w-full pl-10 pr-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500"
              />
            </div>
            
            <select
              value={selectedIsland}
              onChange={(e) => setSelectedIsland(e.target.value)}
              className="px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500"
            >
              <option value="">All Islands</option>
              {islands.map((island) => (
                <option key={island.id} value={island.id}>
                  {island.island_name} ({island.station_name})
                </option>
              ))}
            </select>
          </div>
          
          <button
            onClick={() => setShowModal(true)}
            className="ml-4 flex items-center space-x-2 px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700"
          >
            <Plus className="h-5 w-5" />
            <span>Add Dispenser</span>
          </button>
        </div>

        {loading ? (
          <div className="flex justify-center items-center h-64">
            <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600"></div>
          </div>
        ) : filteredDispensers.length === 0 ? (
          <div className="bg-white rounded-lg shadow p-12 text-center">
            <Zap className="h-16 w-16 text-gray-300 mx-auto mb-4" />
            <h3 className="text-lg font-medium text-gray-900 mb-2">No dispensers found</h3>
            <p className="text-gray-600 mb-4">Get started by creating your first fuel dispenser</p>
            <button
              onClick={() => setShowModal(true)}
              className="inline-flex items-center space-x-2 px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700"
            >
              <Plus className="h-5 w-5" />
              <span>Add Dispenser</span>
            </button>
          </div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {filteredDispensers.map((dispenser) => (
              <div key={dispenser.id} className="bg-white rounded-lg shadow hover:shadow-lg transition-shadow p-6">
                <div className="flex items-start justify-between mb-4">
                  <div className="flex items-center space-x-3">
                    <div className="p-3 bg-green-100 rounded-lg">
                      <Zap className="h-6 w-6 text-green-600" />
                    </div>
                    <div>
                      <h3 className="font-bold text-lg text-gray-900">{dispenser.dispenser_name}</h3>
                      <p className="text-sm text-gray-500">{dispenser.dispenser_code}</p>
                    </div>
                  </div>
                  <span className={`px-2 py-1 rounded-full text-xs font-semibold ${
                    dispenser.is_active ? 'bg-green-100 text-green-800' : 'bg-red-100 text-red-800'
                  }`}>
                    {dispenser.is_active ? 'Active' : 'Inactive'}
                  </span>
                </div>
                
                <div className="space-y-2 mb-4">
                  <div>
                    <p className="text-xs text-gray-500 mb-1">Island</p>
                    <p className="text-sm font-medium text-gray-900">{dispenser.island_name || 'N/A'}</p>
                  </div>
                  
                  <div>
                    <p className="text-xs text-gray-500 mb-1">Station</p>
                    <p className="text-sm text-gray-700">{dispenser.station_name || 'N/A'}</p>
                  </div>
                  
                  {dispenser.model && (
                    <div>
                      <p className="text-xs text-gray-500 mb-1">Model</p>
                      <p className="text-sm text-gray-700">{dispenser.model}</p>
                    </div>
                  )}
                  
                  {dispenser.serial_number && (
                    <div>
                      <p className="text-xs text-gray-500 mb-1">Serial Number</p>
                      <p className="text-sm text-gray-700 font-mono">{dispenser.serial_number}</p>
                    </div>
                  )}
                  
                  <div className="flex items-center justify-between pt-2 border-t">
                    <div>
                      <p className="text-xs text-gray-500">Meters</p>
                      <p className="text-lg font-bold text-blue-600">{dispenser.meter_count || 0}</p>
                    </div>
                  </div>
                </div>

                <div className="flex items-center justify-between pt-4 border-t">
                  <button
                    onClick={() => router.push(`/meters?dispenser=${dispenser.id}`)}
                    className="text-sm text-blue-600 hover:text-blue-800 font-medium"
                  >
                    View Meters →
                  </button>
                  <div className="flex items-center space-x-2">
                    <button className="p-2 text-blue-600 hover:bg-blue-50 rounded">
                      <Edit className="h-4 w-4" />
                    </button>
                    <button className="p-2 text-red-600 hover:bg-red-50 rounded">
                      <Trash2 className="h-4 w-4" />
                    </button>
                  </div>
                </div>
              </div>
            ))}
          </div>
        )}

        {/* Create Modal */}
        {showModal && (
          <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
            <div className="bg-white rounded-lg p-8 max-w-2xl w-full">
              <h2 className="text-2xl font-bold mb-6">Add New Dispenser</h2>
              <form onSubmit={handleCreate}>
                <div className="grid grid-cols-2 gap-4">
                  <div className="col-span-2">
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      Dispenser Name *
                    </label>
                    <input
                      type="text"
                      required
                      value={formData.dispenser_name}
                      onChange={(e) => setFormData({ ...formData, dispenser_name: e.target.value })}
                      className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500"
                      placeholder="e.g., Pump 1, Dispenser A"
                    />
                  </div>
                  
                  <div className="col-span-2">
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      Island *
                    </label>
                    <select
                      required
                      value={formData.island_id}
                      onChange={(e) => setFormData({ ...formData, island_id: parseInt(e.target.value) })}
                      className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500"
                    >
                      <option value={0}>Select Island</option>
                      {islands.map((island) => (
                        <option key={island.id} value={island.id}>
                          {island.island_name} - {island.station_name}
                        </option>
                      ))}
                    </select>
                  </div>
                  
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      Model
                    </label>
                    <input
                      type="text"
                      value={formData.model}
                      onChange={(e) => setFormData({ ...formData, model: e.target.value })}
                      className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500"
                      placeholder="e.g., Gilbarco, Wayne"
                    />
                  </div>
                  
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      Manufacturer
                    </label>
                    <input
                      type="text"
                      value={formData.manufacturer}
                      onChange={(e) => setFormData({ ...formData, manufacturer: e.target.value })}
                      className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500"
                    />
                  </div>
                  
                  <div className="col-span-2">
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      Serial Number
                    </label>
                    <input
                      type="text"
                      value={formData.serial_number}
                      onChange={(e) => setFormData({ ...formData, serial_number: e.target.value })}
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
                    Create Dispenser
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



