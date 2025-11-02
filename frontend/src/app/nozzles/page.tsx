'use client'

import { useState, useEffect } from 'react'
import { useRouter, useSearchParams } from 'next/navigation'
import Sidebar from '@/components/Sidebar'
import { Plus, Edit, Trash2, Search, Fuel } from 'lucide-react'
import { useToast } from '@/components/Toast'

interface Nozzle {
  id: number
  nozzle_number: string
  nozzle_name: string
  meter_id: number
  meter_name?: string
  dispenser_name?: string
  island_name?: string
  station_name?: string
  product_id: number
  product_name?: string
  unit_price?: number
  is_active: boolean
}

interface Meter {
  id: number
  meter_number: string
  meter_name: string
  dispenser_name?: string
}

interface Product {
  id: number
  name: string
  unit_price: number
}

export default function NozzlesPage() {
  const router = useRouter()
  const searchParams = useSearchParams()
  const toast = useToast()
  const [nozzles, setNozzles] = useState<Nozzle[]>([])
  const [meters, setMeters] = useState<Meter[]>([])
  const [products, setProducts] = useState<Product[]>([])
  const [loading, setLoading] = useState(true)
  const [searchTerm, setSearchTerm] = useState('')
  const [showModal, setShowModal] = useState(false)
  const [selectedMeter, setSelectedMeter] = useState<string>('')
  const [formData, setFormData] = useState({
    nozzle_name: '',
    meter_id: 0,
    product_id: 0
  })

  useEffect(() => {
    const token = localStorage.getItem('access_token')
    if (!token) {
      router.push('/login')
      return
    }
    
    const meterId = searchParams?.get('meter')
    if (meterId) {
      setSelectedMeter(meterId)
    }
    
    fetchData()
  }, [router, searchParams])

  const fetchData = async () => {
    try {
      const token = localStorage.getItem('access_token')
      
      const nozzlesResponse = await fetch('http://localhost:8000/api/nozzles/', {
        headers: { Authorization: `Bearer ${token}` }
      })
      
      const metersResponse = await fetch('http://localhost:8000/api/meters/', {
        headers: { Authorization: `Bearer ${token}` }
      })
      
      const productsResponse = await fetch('http://localhost:8000/api/items/', {
        headers: { Authorization: `Bearer ${token}` }
      })

      if (nozzlesResponse.ok) {
        const data = await nozzlesResponse.json()
        setNozzles(data)
      } else {
        toast.error('Failed to load nozzles')
      }
      
      if (metersResponse.ok) {
        setMeters(await metersResponse.json())
      }
      
      if (productsResponse.ok) {
        const allProducts = await productsResponse.json()
        setProducts(allProducts.filter((p: Product) => 
          p.name.toLowerCase().includes('diesel') || 
          p.name.toLowerCase().includes('petrol') || 
          p.name.toLowerCase().includes('fuel')
        ))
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
    
    if (formData.meter_id === 0 || formData.product_id === 0) {
      toast.error('Please select meter and product')
      return
    }
    
    try {
      const token = localStorage.getItem('access_token')
      const response = await fetch('http://localhost:8000/api/nozzles/', {
        method: 'POST',
        headers: {
          Authorization: `Bearer ${token}`,
          'Content-Type': 'application/json'
        },
        body: JSON.stringify(formData)
      })
      
      if (response.ok) {
        toast.success('Nozzle created successfully!')
        setShowModal(false)
        fetchData()
        setFormData({
          nozzle_name: '',
          meter_id: 0,
          product_id: 0
        })
      } else {
        const error = await response.json()
        toast.error(error.detail || 'Failed to create nozzle')
      }
    } catch (error) {
      console.error('Error creating nozzle:', error)
      toast.error('Error connecting to server')
    }
  }

  const filteredNozzles = nozzles.filter(nozzle => {
    const matchesSearch = nozzle.nozzle_name.toLowerCase().includes(searchTerm.toLowerCase()) ||
                         nozzle.nozzle_number.toLowerCase().includes(searchTerm.toLowerCase()) ||
                         (nozzle.product_name && nozzle.product_name.toLowerCase().includes(searchTerm.toLowerCase()))
    const matchesMeter = !selectedMeter || nozzle.meter_id.toString() === selectedMeter
    return matchesSearch && matchesMeter
  })

  return (
    <div className="flex h-screen bg-gray-100">
      <Sidebar />
      <div className="flex-1 overflow-auto p-8">
        <div className="mb-6">
          <h1 className="text-3xl font-bold text-gray-900">Nozzles</h1>
          <p className="text-gray-600 mt-1">Manage fuel nozzles and product mapping</p>
        </div>

        <div className="flex items-center justify-between mb-6">
          <div className="flex items-center space-x-4 flex-1">
            <div className="relative flex-1 max-w-md">
              <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 text-gray-400 h-5 w-5" />
              <input
                type="text"
                placeholder="Search nozzles..."
                value={searchTerm}
                onChange={(e) => setSearchTerm(e.target.value)}
                className="w-full pl-10 pr-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500"
              />
            </div>
            
            <select
              value={selectedMeter}
              onChange={(e) => setSelectedMeter(e.target.value)}
              className="px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500"
            >
              <option value="">All Meters</option>
              {meters.map((meter) => (
                <option key={meter.id} value={meter.id}>
                  {meter.meter_name} ({meter.dispenser_name})
                </option>
              ))}
            </select>
          </div>
          
          <button
            onClick={() => setShowModal(true)}
            className="ml-4 flex items-center space-x-2 px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700"
          >
            <Plus className="h-5 w-5" />
            <span>Add Nozzle</span>
          </button>
        </div>

        {loading ? (
          <div className="flex justify-center items-center h-64">
            <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600"></div>
          </div>
        ) : filteredNozzles.length === 0 ? (
          <div className="bg-white rounded-lg shadow p-12 text-center">
            <Fuel className="h-16 w-16 text-gray-300 mx-auto mb-4" />
            <h3 className="text-lg font-medium text-gray-900 mb-2">No nozzles found</h3>
            <p className="text-gray-600 mb-4">Get started by creating your first fuel nozzle</p>
            <button
              onClick={() => setShowModal(true)}
              className="inline-flex items-center space-x-2 px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700"
            >
              <Plus className="h-5 w-5" />
              <span>Add Nozzle</span>
            </button>
          </div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
            {filteredNozzles.map((nozzle) => (
              <div key={nozzle.id} className="bg-white rounded-lg shadow hover:shadow-lg transition-shadow p-4">
                <div className="flex items-start justify-between mb-3">
                  <div className="flex items-center space-x-2">
                    <div className={`p-2 rounded-lg ${
                      nozzle.product_name?.toLowerCase().includes('diesel') ? 'bg-yellow-100' :
                      nozzle.product_name?.toLowerCase().includes('petrol') ? 'bg-red-100' :
                      'bg-blue-100'
                    }`}>
                      <Fuel className={`h-5 w-5 ${
                        nozzle.product_name?.toLowerCase().includes('diesel') ? 'text-yellow-600' :
                        nozzle.product_name?.toLowerCase().includes('petrol') ? 'text-red-600' :
                        'text-blue-600'
                      }`} />
                    </div>
                    <div>
                      <h3 className="font-bold text-sm text-gray-900">{nozzle.nozzle_name}</h3>
                      <p className="text-xs text-gray-500">{nozzle.nozzle_number}</p>
                    </div>
                  </div>
                  <span className={`px-2 py-1 rounded-full text-xs font-semibold ${
                    nozzle.is_active ? 'bg-green-100 text-green-800' : 'bg-red-100 text-red-800'
                  }`}>
                    {nozzle.is_active ? 'Active' : 'Off'}
                  </span>
                </div>
                
                <div className="space-y-2 mb-3">
                  <div className={`p-2 rounded-lg text-center ${
                    nozzle.product_name?.toLowerCase().includes('diesel') ? 'bg-yellow-50 border border-yellow-200' :
                    nozzle.product_name?.toLowerCase().includes('petrol') ? 'bg-red-50 border border-red-200' :
                    'bg-blue-50 border border-blue-200'
                  }`}>
                    <p className="text-xs text-gray-600">Product</p>
                    <p className={`font-bold text-sm ${
                      nozzle.product_name?.toLowerCase().includes('diesel') ? 'text-yellow-800' :
                      nozzle.product_name?.toLowerCase().includes('petrol') ? 'text-red-800' :
                      'text-blue-800'
                    }`}>
                      {nozzle.product_name || 'N/A'}
                    </p>
                    {nozzle.unit_price && (
                      <p className="text-xs text-gray-600 mt-1">
                        ${Number(nozzle.unit_price).toFixed(2)}/L
                      </p>
                    )}
                  </div>
                  
                  <div className="text-xs space-y-1">
                    <p className="text-gray-500">
                      <span className="font-medium">Meter:</span> {nozzle.meter_name}
                    </p>
                    <p className="text-gray-500">
                      <span className="font-medium">Dispenser:</span> {nozzle.dispenser_name}
                    </p>
                    <p className="text-gray-500">
                      <span className="font-medium">Station:</span> {nozzle.station_name}
                    </p>
                  </div>
                </div>

                <div className="flex items-center justify-between pt-3 border-t">
                  <button
                    onClick={() => router.push(`/cashier?nozzle=${nozzle.id}`)}
                    className="flex-1 text-xs text-blue-600 hover:text-blue-800 font-medium mr-2"
                  >
                    Use in POS →
                  </button>
                  <div className="flex items-center space-x-1">
                    <button className="p-1.5 text-blue-600 hover:bg-blue-50 rounded">
                      <Edit className="h-3 w-3" />
                    </button>
                    <button className="p-1.5 text-red-600 hover:bg-red-50 rounded">
                      <Trash2 className="h-3 w-3" />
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
              <h2 className="text-2xl font-bold mb-6">Add New Nozzle</h2>
              <form onSubmit={handleCreate}>
                <div className="space-y-4">
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      Nozzle Name *
                    </label>
                    <input
                      type="text"
                      required
                      value={formData.nozzle_name}
                      onChange={(e) => setFormData({ ...formData, nozzle_name: e.target.value })}
                      className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500"
                      placeholder="e.g., Nozzle 1, Diesel Nozzle A"
                    />
                  </div>
                  
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      Meter *
                    </label>
                    <select
                      required
                      value={formData.meter_id}
                      onChange={(e) => setFormData({ ...formData, meter_id: parseInt(e.target.value) })}
                      className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500"
                    >
                      <option value={0}>Select Meter</option>
                      {meters.map((meter) => (
                        <option key={meter.id} value={meter.id}>
                          {meter.meter_name} - {meter.dispenser_name}
                        </option>
                      ))}
                    </select>
                  </div>
                  
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      Product (Fuel Type) *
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
                          {product.name} - ${Number(product.unit_price).toFixed(2)}/L
                        </option>
                      ))}
                    </select>
                  </div>
                  
                  <div className="bg-blue-50 border border-blue-200 rounded-lg p-4">
                    <p className="text-sm text-blue-800">
                      <strong>Note:</strong> The nozzle will dispense the selected product at the current market price. Make sure the product is linked to the correct tank.
                    </p>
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
                    Create Nozzle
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



