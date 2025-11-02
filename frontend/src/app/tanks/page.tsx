'use client'

import { useState, useEffect } from 'react'
import { useRouter, useSearchParams } from 'next/navigation'
import Sidebar from '@/components/Sidebar'
import { Plus, Edit, Trash2, Search, Droplet, AlertTriangle } from 'lucide-react'
import { useToast } from '@/components/Toast'

interface Tank {
  id: number
  tank_number: string
  tank_name: string
  station_id: number
  station_name?: string
  product_id: number
  product_name?: string
  capacity: number
  current_stock: number
  reorder_level: number
  unit_of_measure: string
  is_active: boolean
}

interface Station {
  id: number
  station_code: string
  station_name: string
}

interface Product {
  id: number
  item_number: string
  name: string
}

export default function TanksPage() {
  const router = useRouter()
  const searchParams = useSearchParams()
  const toast = useToast()
  const [tanks, setTanks] = useState<Tank[]>([])
  const [stations, setStations] = useState<Station[]>([])
  const [products, setProducts] = useState<Product[]>([])
  const [loading, setLoading] = useState(true)
  const [searchTerm, setSearchTerm] = useState('')
  const [showModal, setShowModal] = useState(false)
  const [selectedStation, setSelectedStation] = useState<string>('')
  const [editingId, setEditingId] = useState<number | null>(null)
  const [formData, setFormData] = useState({
    tank_name: '',
    station_id: 0,
    product_id: 0,
    capacity: 10000,
    current_stock: 0,
    min_stock_level: 2000,
    is_active: true
  })

  useEffect(() => {
    const token = localStorage.getItem('access_token')
    if (!token) {
      router.push('/login')
      return
    }
    
    const stationId = searchParams?.get('station')
    if (stationId) {
      setSelectedStation(stationId)
    }
    
    fetchData()
  }, [router, searchParams])

  const fetchData = async () => {
    try {
      const token = localStorage.getItem('access_token')
      
      // Fetch tanks
      const tanksResponse = await fetch('http://localhost:8000/api/tanks/', {
        headers: { Authorization: `Bearer ${token}` }
      })
      
      // Fetch stations
      const stationsResponse = await fetch('http://localhost:8000/api/stations/', {
        headers: { Authorization: `Bearer ${token}` }
      })
      
      // Fetch products (fuel items)
      const productsResponse = await fetch('http://localhost:8000/api/items/', {
        headers: { Authorization: `Bearer ${token}` }
      })

      if (tanksResponse.ok) {
        const tanksData = await tanksResponse.json()
        setTanks(tanksData)
      } else {
        toast.error('Failed to load tanks')
      }
      
      if (stationsResponse.ok) {
        setStations(await stationsResponse.json())
      }
      
      if (productsResponse.ok) {
        const allProducts = await productsResponse.json()
        // Filter only inventory items (fuel)
        setProducts(allProducts.filter((p: Product) => p.name.toLowerCase().includes('diesel') || p.name.toLowerCase().includes('petrol') || p.name.toLowerCase().includes('fuel')))
      }
      
    } catch (error) {
      console.error('Error fetching data:', error)
      toast.error('Error connecting to server')
    } finally {
      setLoading(false)
    }
  }

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    
    if (formData.station_id === 0 || formData.product_id === 0) {
      toast.error('Please select station and product')
      return
    }
    
    try {
      const token = localStorage.getItem('access_token')
      const url = editingId 
        ? `http://localhost:8000/api/tanks/${editingId}` 
        : 'http://localhost:8000/api/tanks/'
      
      const response = await fetch(url, {
        method: editingId ? 'PUT' : 'POST',
        headers: {
          Authorization: `Bearer ${token}`,
          'Content-Type': 'application/json'
        },
        body: JSON.stringify(formData)
      })
      
      if (response.ok) {
        toast.success(editingId ? 'Tank updated successfully!' : 'Tank created successfully!')
        setShowModal(false)
        setEditingId(null)
        fetchData()
        resetForm()
      } else {
        const error = await response.json()
        toast.error(error.detail || `Failed to ${editingId ? 'update' : 'create'} tank`)
      }
    } catch (error) {
      console.error(`Error ${editingId ? 'updating' : 'creating'} tank:`, error)
      toast.error('Error connecting to server')
    }
  }

  const handleEdit = (tank: Tank) => {
    setEditingId(tank.id)
    setFormData({
      tank_name: tank.tank_name,
      station_id: tank.station_id,
      product_id: tank.product_id,
      capacity: tank.capacity,
      current_stock: tank.current_stock,
      min_stock_level: tank.reorder_level || 2000,
      is_active: tank.is_active
    })
    setShowModal(true)
  }

  const handleDelete = async (id: number) => {
    if (!confirm('Are you sure you want to delete this tank?')) {
      return
    }
    
    try {
      const token = localStorage.getItem('access_token')
      const response = await fetch(`http://localhost:8000/api/tanks/${id}`, {
        method: 'DELETE',
        headers: {
          Authorization: `Bearer ${token}`
        }
      })
      
      if (response.ok) {
        toast.success('Tank deleted successfully!')
        fetchData()
      } else {
        const error = await response.json()
        toast.error(error.detail || 'Failed to delete tank')
      }
    } catch (error) {
      console.error('Error deleting tank:', error)
      toast.error('Error connecting to server')
    }
  }

  const resetForm = () => {
    setFormData({
      tank_name: '',
      station_id: 0,
      product_id: 0,
      capacity: 10000,
      current_stock: 0,
      min_stock_level: 2000,
      is_active: true
    })
    setEditingId(null)
  }

  const filteredTanks = tanks.filter(tank => {
    const matchesSearch = tank.tank_name.toLowerCase().includes(searchTerm.toLowerCase()) ||
                         tank.tank_number.toLowerCase().includes(searchTerm.toLowerCase()) ||
                         (tank.product_name && tank.product_name.toLowerCase().includes(searchTerm.toLowerCase()))
    
    const matchesStation = !selectedStation || tank.station_id.toString() === selectedStation
    
    return matchesSearch && matchesStation
  })

  const getFillPercentage = (current: number, capacity: number) => {
    return capacity > 0 ? (current / capacity) * 100 : 0
  }

  const getFillColor = (percentage: number) => {
    if (percentage >= 75) return 'bg-green-500'
    if (percentage >= 50) return 'bg-blue-500'
    if (percentage >= 25) return 'bg-yellow-500'
    return 'bg-red-500'
  }

  const isLowStock = (current: number, reorder: number) => {
    return current <= reorder
  }

  return (
    <div className="flex h-screen bg-gray-100">
      <Sidebar />
      <div className="flex-1 overflow-auto p-8">
        <div className="mb-6">
          <h1 className="text-3xl font-bold text-gray-900">Tanks</h1>
          <p className="text-gray-600 mt-1">Manage fuel storage tanks and inventory</p>
        </div>

        <div className="flex items-center justify-between mb-6">
          <div className="flex items-center space-x-4 flex-1">
            <div className="relative flex-1 max-w-md">
              <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 text-gray-400 h-5 w-5" />
              <input
                type="text"
                placeholder="Search tanks..."
                value={searchTerm}
                onChange={(e) => setSearchTerm(e.target.value)}
                className="w-full pl-10 pr-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
              />
            </div>
            
            <select
              value={selectedStation}
              onChange={(e) => setSelectedStation(e.target.value)}
              className="px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500"
            >
              <option value="">All Stations</option>
              {stations.map((station) => (
                <option key={station.id} value={station.id}>
                  {station.station_name}
                </option>
              ))}
            </select>
          </div>
          
          <button
            onClick={() => {
              resetForm()
              setShowModal(true)
            }}
            className="ml-4 flex items-center space-x-2 px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors"
          >
            <Plus className="h-5 w-5" />
            <span>Add Tank</span>
          </button>
        </div>

        {loading ? (
          <div className="flex justify-center items-center h-64">
            <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600"></div>
          </div>
        ) : filteredTanks.length === 0 ? (
          <div className="bg-white rounded-lg shadow p-12 text-center">
            <Droplet className="h-16 w-16 text-gray-300 mx-auto mb-4" />
            <h3 className="text-lg font-medium text-gray-900 mb-2">No tanks found</h3>
            <p className="text-gray-600 mb-4">Get started by creating your first storage tank</p>
            <button
              onClick={() => setShowModal(true)}
              className="inline-flex items-center space-x-2 px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700"
            >
              <Plus className="h-5 w-5" />
              <span>Add Tank</span>
            </button>
          </div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {filteredTanks.map((tank) => {
              const fillPercentage = getFillPercentage(tank.current_stock, tank.capacity)
              const lowStock = isLowStock(tank.current_stock, tank.reorder_level)
              
              return (
                <div key={tank.id} className="bg-white rounded-lg shadow hover:shadow-lg transition-shadow p-6">
                  <div className="flex items-start justify-between mb-4">
                    <div className="flex items-center space-x-3">
                      <div className={`p-3 rounded-lg ${lowStock ? 'bg-red-100' : 'bg-blue-100'}`}>
                        <Droplet className={`h-6 w-6 ${lowStock ? 'text-red-600' : 'text-blue-600'}`} />
                      </div>
                      <div>
                        <h3 className="font-bold text-lg text-gray-900">{tank.tank_name}</h3>
                        <p className="text-sm text-gray-500">{tank.tank_number}</p>
                      </div>
                    </div>
                    <span className={`px-2 py-1 rounded-full text-xs font-semibold ${
                      tank.is_active ? 'bg-green-100 text-green-800' : 'bg-red-100 text-red-800'
                    }`}>
                      {tank.is_active ? 'Active' : 'Inactive'}
                    </span>
                  </div>
                  
                  {lowStock && (
                    <div className="mb-4 p-2 bg-red-50 border border-red-200 rounded flex items-center space-x-2">
                      <AlertTriangle className="h-4 w-4 text-red-600" />
                      <span className="text-xs text-red-800 font-medium">Low Stock Alert!</span>
                    </div>
                  )}
                  
                  <div className="space-y-3 mb-4">
                    <div>
                      <p className="text-xs text-gray-500 mb-1">Product</p>
                      <p className="text-sm font-medium text-gray-900">{tank.product_name || 'N/A'}</p>
                    </div>
                    
                    <div>
                      <p className="text-xs text-gray-500 mb-1">Station</p>
                      <p className="text-sm text-gray-700">{tank.station_name || 'N/A'}</p>
                    </div>
                    
                    <div>
                      <div className="flex justify-between items-center mb-2">
                        <span className="text-xs text-gray-500">Current Stock</span>
                        <span className="text-sm font-bold text-gray-900">
                          {Number(tank.current_stock || 0).toFixed(2)} L
                        </span>
                      </div>
                      
                      {/* Progress Bar */}
                      <div className="w-full bg-gray-200 rounded-full h-2.5 mb-1">
                        <div
                          className={`h-2.5 rounded-full transition-all ${getFillColor(fillPercentage)}`}
                          style={{ width: `${Math.min(fillPercentage, 100)}%` }}
                        ></div>
                      </div>
                      
                      <div className="flex justify-between text-xs text-gray-500">
                        <span>{fillPercentage.toFixed(1)}% Full</span>
                        <span>Capacity: {Number(tank.capacity || 0).toLocaleString()} L</span>
                      </div>
                    </div>
                    
                    <div className="flex justify-between text-xs pt-2 border-t">
                      <span className="text-gray-500">Reorder Level:</span>
                      <span className="font-medium text-gray-700">
                        {Number(tank.reorder_level || 0).toLocaleString()} L
                      </span>
                    </div>
                  </div>

                  <div className="flex items-center justify-between pt-4 border-t">
                    <button
                      onClick={() => router.push(`/tank-dips?tank=${tank.id}`)}
                      className="text-sm text-blue-600 hover:text-blue-800 font-medium"
                    >
                      Record Dip →
                    </button>
                    <div className="flex items-center space-x-2">
                      <button 
                        onClick={() => handleEdit(tank)}
                        className="p-2 text-blue-600 hover:bg-blue-50 rounded"
                        title="Edit Tank"
                      >
                        <Edit className="h-4 w-4" />
                      </button>
                      <button 
                        onClick={() => handleDelete(tank.id)}
                        className="p-2 text-red-600 hover:bg-red-50 rounded"
                        title="Delete Tank"
                      >
                        <Trash2 className="h-4 w-4" />
                      </button>
                    </div>
                  </div>
                </div>
              )
            })}
          </div>
        )}

        {/* Create/Edit Modal */}
        {showModal && (
          <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
            <div className="bg-white rounded-lg p-8 max-w-2xl w-full max-h-[90vh] overflow-y-auto">
              <h2 className="text-2xl font-bold mb-6">
                {editingId ? 'Edit Tank' : 'Add New Tank'}
              </h2>
              <form onSubmit={handleSubmit}>
                <div className="grid grid-cols-2 gap-4 mb-4">
                  <div className="col-span-2">
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      Tank Name *
                    </label>
                    <input
                      type="text"
                      required
                      value={formData.tank_name}
                      onChange={(e) => setFormData({ ...formData, tank_name: e.target.value })}
                      className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500"
                      placeholder="e.g., Diesel Tank 1"
                    />
                  </div>
                  
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      Station *
                    </label>
                    <select
                      required
                      value={formData.station_id}
                      onChange={(e) => setFormData({ ...formData, station_id: parseInt(e.target.value) })}
                      className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500"
                    >
                      <option value={0}>Select Station</option>
                      {stations.map((station) => (
                        <option key={station.id} value={station.id}>
                          {station.station_name}
                        </option>
                      ))}
                    </select>
                  </div>
                  
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      Product (Fuel) *
                    </label>
                    <select
                      required
                      value={formData.product_id}
                      onChange={(e) => setFormData({ ...formData, product_id: parseInt(e.target.value) })}
                      className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500"
                    >
                      <option value={0}>Select Product</option>
                      {products.map((product) => (
                        <option key={product.id} value={product.id}>
                          {product.name}
                        </option>
                      ))}
                    </select>
                  </div>
                  
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      Capacity (Liters) *
                    </label>
                    <input
                      type="number"
                      required
                      min="0"
                      step="0.01"
                      value={formData.capacity}
                      onChange={(e) => setFormData({ ...formData, capacity: parseFloat(e.target.value) })}
                      className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500"
                    />
                  </div>
                  
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      Current Stock (Liters)
                    </label>
                    <input
                      type="number"
                      min="0"
                      step="0.01"
                      value={formData.current_stock}
                      onChange={(e) => setFormData({ ...formData, current_stock: parseFloat(e.target.value) })}
                      className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500"
                    />
                  </div>
                  
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      Minimum Stock Level (Liters)
                    </label>
                    <input
                      type="number"
                      min="0"
                      step="0.01"
                      value={formData.min_stock_level}
                      onChange={(e) => setFormData({ ...formData, min_stock_level: parseFloat(e.target.value) })}
                      className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500"
                    />
                  </div>
                </div>
                
                <div className="bg-blue-50 border border-blue-200 rounded-lg p-4 mb-6">
                  <p className="text-sm text-blue-800">
                    <strong>Note:</strong> Each tank is dedicated to a single product. Select the fuel type this tank will store.
                  </p>
                </div>
                
                <div className="flex justify-end space-x-3">
                  <button
                    type="button"
                    onClick={() => {
                      setShowModal(false)
                      resetForm()
                    }}
                    className="px-4 py-2 border border-gray-300 rounded-lg hover:bg-gray-50"
                  >
                    Cancel
                  </button>
                  <button
                    type="submit"
                    className="px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700"
                  >
                    {editingId ? 'Update Tank' : 'Add Tank'}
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

