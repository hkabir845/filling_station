'use client'

import { useState, useEffect } from 'react'
import { useRouter } from 'next/navigation'
import Sidebar from '@/components/Sidebar'
import { Plus, Edit, Trash2, Search, Package, Box, Wrench } from 'lucide-react'
import { useToast } from '@/components/Toast'
import api from '@/lib/api'

interface Item {
  id: number
  item_number: string
  name: string
  description?: string
  item_type: 'INVENTORY' | 'NON_INVENTORY' | 'SERVICE'
  unit_price: number
  cost: number
  quantity_on_hand: number
  unit: string
  is_active: boolean
}

export default function ItemsPage() {
  const router = useRouter()
  const toast = useToast()
  const [items, setItems] = useState<Item[]>([])
  const [loading, setLoading] = useState(true)
  const [searchTerm, setSearchTerm] = useState('')
  const [showModal, setShowModal] = useState(false)
  const [filterType, setFilterType] = useState<string>('ALL')
  const [editingId, setEditingId] = useState<number | null>(null)
  const [formData, setFormData] = useState({
    name: '',
    description: '',
    item_type: 'INVENTORY' as 'INVENTORY' | 'NON_INVENTORY' | 'SERVICE',
    unit_price: 0,
    cost: 0,
    quantity_on_hand: 0,
    unit: 'Liters'
  })

  useEffect(() => {
    const token = localStorage.getItem('access_token')
    if (!token) {
      router.push('/login')
      return
    }
    fetchItems()
  }, [router])

  const fetchItems = async () => {
    try {
      const token = localStorage.getItem('access_token')
      const response = await api.get('/items/', {
        headers: { Authorization: `Bearer ${token}` }
      })

      if (response.status === 200) {
        setItems(response.data)
      }
    } catch (error) {
      console.error('Error fetching items:', error)
      toast.error('Failed to load items')
    } finally {
      setLoading(false)
    }
  }

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()

    try {
      const token = localStorage.getItem('access_token')
      const url = editingId ? `/items/${editingId}` : '/items/'

      const response = await api({
        method: editingId ? 'PUT' : 'POST',
        url,
        data: formData,
        headers: {
          Authorization: `Bearer ${token}`,
          'Content-Type': 'application/json'
        }
      })

      if (response.status === 200 || response.status === 201) {
        toast.success(editingId ? 'Item updated successfully!' : 'Item created successfully!')
        setShowModal(false)
        setEditingId(null)
        fetchItems()
        resetForm()
      }
    } catch (error: any) {
      console.error(`Error ${editingId ? 'updating' : 'creating'} item:`, error)
      toast.error(error.response?.data?.detail || `Failed to ${editingId ? 'update' : 'create'} item`)
    }
  }

  const handleEdit = (item: Item) => {
    setEditingId(item.id)
    setFormData({
      name: item.name,
      description: item.description || '',
      item_type: item.item_type,
      unit_price: item.unit_price,
      cost: item.cost,
      quantity_on_hand: item.quantity_on_hand,
      unit: item.unit
    })
    setShowModal(true)
  }

  const handleDelete = async (id: number) => {
    if (!confirm('Are you sure you want to delete this item?')) {
      return
    }

    try {
      const token = localStorage.getItem('access_token')
      const response = await api.delete(`/items/${id}`, {
        headers: { Authorization: `Bearer ${token}` }
      })

      if (response.status === 204 || response.status === 200) {
        toast.success('Item deleted successfully!')
        fetchItems()
      }
    } catch (error: any) {
      console.error('Error deleting item:', error)
      toast.error(error.response?.data?.detail || 'Failed to delete item')
    }
  }

  const resetForm = () => {
    setFormData({
      name: '',
      description: '',
      item_type: 'INVENTORY',
      unit_price: 0,
      cost: 0,
      quantity_on_hand: 0,
      unit: 'Liters'
    })
    setEditingId(null)
  }

  const filteredItems = items.filter(item => {
    const matchesSearch = item.name.toLowerCase().includes(searchTerm.toLowerCase()) ||
                         item.item_number.toLowerCase().includes(searchTerm.toLowerCase()) ||
                         (item.description && item.description.toLowerCase().includes(searchTerm.toLowerCase()))

    const matchesType = filterType === 'ALL' || item.item_type === filterType

    return matchesSearch && matchesType
  })

  const getItemIcon = (type: string) => {
    switch (type) {
      case 'INVENTORY':
        return <Package className="h-6 w-6" />
      case 'NON_INVENTORY':
        return <Box className="h-6 w-6" />
      case 'SERVICE':
        return <Wrench className="h-6 w-6" />
      default:
        return <Package className="h-6 w-6" />
    }
  }

  const getItemColor = (type: string) => {
    switch (type) {
      case 'INVENTORY':
        return 'bg-blue-100 text-blue-600'
      case 'NON_INVENTORY':
        return 'bg-purple-100 text-purple-600'
      case 'SERVICE':
        return 'bg-green-100 text-green-600'
      default:
        return 'bg-gray-100 text-gray-600'
    }
  }

  const itemTypeCounts = {
    ALL: items.length,
    INVENTORY: items.filter(i => i.item_type === 'INVENTORY').length,
    NON_INVENTORY: items.filter(i => i.item_type === 'NON_INVENTORY').length,
    SERVICE: items.filter(i => i.item_type === 'SERVICE').length,
  }

  return (
    <div className="flex h-screen bg-gray-100">
      <Sidebar />
      <div className="flex-1 overflow-auto p-8">
        <div className="mb-6">
          <h1 className="text-3xl font-bold text-gray-900">Products & Services</h1>
          <p className="text-gray-600 mt-1">Manage inventory, non-inventory items, and services</p>
        </div>

        {/* Filter Tabs */}
        <div className="mb-6 flex items-center space-x-2 overflow-x-auto">
          {['ALL', 'INVENTORY', 'NON_INVENTORY', 'SERVICE'].map((type) => (
            <button
              key={type}
              onClick={() => setFilterType(type)}
              className={`px-4 py-2 rounded-lg font-medium whitespace-nowrap transition-colors ${
                filterType === type
                  ? 'bg-blue-600 text-white'
                  : 'bg-white text-gray-700 hover:bg-gray-50'
              }`}
            >
              {type.replace('_', ' ')} ({itemTypeCounts[type as keyof typeof itemTypeCounts]})
            </button>
          ))}
        </div>

        <div className="flex items-center justify-between mb-6">
          <div className="relative flex-1 max-w-md">
            <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 text-gray-400 h-5 w-5" />
            <input
              type="text"
              placeholder="Search items..."
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
              className="w-full pl-10 pr-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
            />
          </div>

          <button
            onClick={() => {
              resetForm()
              setShowModal(true)
            }}
            className="ml-4 flex items-center space-x-2 px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors"
          >
            <Plus className="h-5 w-5" />
            <span>Add Item</span>
          </button>
        </div>

        {loading ? (
          <div className="flex justify-center items-center h-64">
            <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600"></div>
          </div>
        ) : filteredItems.length === 0 ? (
          <div className="bg-white rounded-lg shadow p-12 text-center">
            <Package className="h-16 w-16 text-gray-300 mx-auto mb-4" />
            <h3 className="text-lg font-medium text-gray-900 mb-2">No items found</h3>
            <p className="text-gray-600 mb-4">Get started by creating your first product or service</p>
            <button
              onClick={() => setShowModal(true)}
              className="inline-flex items-center space-x-2 px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700"
            >
              <Plus className="h-5 w-5" />
              <span>Add Item</span>
            </button>
          </div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {filteredItems.map((item) => (
              <div key={item.id} className="bg-white rounded-lg shadow hover:shadow-lg transition-shadow p-6">
                <div className="flex items-start justify-between mb-4">
                  <div className="flex items-center space-x-3">
                    <div className={`p-3 rounded-lg ${getItemColor(item.item_type)}`}>
                      {getItemIcon(item.item_type)}
                    </div>
                    <div>
                      <h3 className="font-bold text-lg text-gray-900">{item.name}</h3>
                      <p className="text-sm text-gray-500">{item.item_number}</p>
                    </div>
                  </div>
                  <span className={`px-2 py-1 rounded-full text-xs font-semibold ${
                    item.is_active ? 'bg-green-100 text-green-800' : 'bg-red-100 text-red-800'
                  }`}>
                    {item.is_active ? 'Active' : 'Inactive'}
                  </span>
                </div>

                {item.description && (
                  <p className="text-sm text-gray-600 mb-4 line-clamp-2">{item.description}</p>
                )}

                <div className="space-y-2 mb-4 text-sm">
                  <div className="flex justify-between">
                    <span className="text-gray-500">Type:</span>
                    <span className="font-medium text-gray-900">{item.item_type.replace('_', ' ')}</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-gray-500">Unit Price:</span>
                    <span className="font-medium text-green-600">${Number(item.unit_price || 0).toFixed(2)}</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-gray-500">Cost:</span>
                    <span className="font-medium text-gray-900">${Number(item.cost || 0).toFixed(2)}</span>
                  </div>
                  {item.item_type === 'INVENTORY' && (
                    <div className="flex justify-between">
                      <span className="text-gray-500">On Hand:</span>
                      <span className="font-medium text-gray-900">
                        {Number(item.quantity_on_hand || 0).toFixed(2)} {item.unit}
                      </span>
                    </div>
                  )}
                </div>

                <div className="flex items-center justify-end space-x-2 pt-4 border-t">
                  <button
                    onClick={() => handleEdit(item)}
                    className="p-2 text-blue-600 hover:bg-blue-50 rounded"
                    title="Edit Item"
                  >
                    <Edit className="h-4 w-4" />
                  </button>
                  <button
                    onClick={() => handleDelete(item.id)}
                    className="p-2 text-red-600 hover:bg-red-50 rounded"
                    title="Delete Item"
                  >
                    <Trash2 className="h-4 w-4" />
                  </button>
                </div>
              </div>
            ))}
          </div>
        )}

        {/* Create/Edit Modal */}
        {showModal && (
          <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
            <div className="bg-white rounded-lg p-8 max-w-2xl w-full max-h-[90vh] overflow-y-auto">
              <h2 className="text-2xl font-bold mb-6">
                {editingId ? 'Edit Item' : 'Add New Item'}
              </h2>
              <form onSubmit={handleSubmit}>
                <div className="grid grid-cols-2 gap-4 mb-4">
                  <div className="col-span-2">
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      Item Name *
                    </label>
                    <input
                      type="text"
                      required
                      value={formData.name}
                      onChange={(e) => setFormData({ ...formData, name: e.target.value })}
                      className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500"
                      placeholder="e.g., Premium Diesel"
                    />
                  </div>

                  <div className="col-span-2">
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      Description
                    </label>
                    <textarea
                      value={formData.description}
                      onChange={(e) => setFormData({ ...formData, description: e.target.value })}
                      className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500"
                      placeholder="Optional description"
                      rows={3}
                    />
                  </div>

                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      Item Type *
                    </label>
                    <select
                      required
                      value={formData.item_type}
                      onChange={(e) => setFormData({ ...formData, item_type: e.target.value as any })}
                      className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500"
                    >
                      <option value="INVENTORY">Inventory</option>
                      <option value="NON_INVENTORY">Non-Inventory</option>
                      <option value="SERVICE">Service</option>
                    </select>
                  </div>

                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      Unit of Measure *
                    </label>
                    <input
                      type="text"
                      required
                      value={formData.unit}
                      onChange={(e) => setFormData({ ...formData, unit: e.target.value })}
                      className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500"
                      placeholder="e.g., Liters, Each, Hours"
                    />
                  </div>

                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      Unit Price (USD) *
                    </label>
                    <input
                      type="number"
                      required
                      min="0"
                      step="0.01"
                      value={formData.unit_price}
                      onChange={(e) => setFormData({ ...formData, unit_price: parseFloat(e.target.value) })}
                      className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500"
                    />
                  </div>

                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      Cost (USD) *
                    </label>
                    <input
                      type="number"
                      required
                      min="0"
                      step="0.01"
                      value={formData.cost}
                      onChange={(e) => setFormData({ ...formData, cost: parseFloat(e.target.value) })}
                      className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500"
                    />
                  </div>

                  {formData.item_type === 'INVENTORY' && (
                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-2">
                        Quantity on Hand
                      </label>
                      <input
                        type="number"
                        min="0"
                        step="0.01"
                        value={formData.quantity_on_hand}
                        onChange={(e) => setFormData({ ...formData, quantity_on_hand: parseFloat(e.target.value) })}
                        className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500"
                      />
                    </div>
                  )}
                </div>

                <div className="bg-blue-50 border border-blue-200 rounded-lg p-4 mb-6">
                  <p className="text-sm text-blue-800">
                    <strong>Item Types:</strong><br />
                    <strong>Inventory:</strong> Track quantities (fuel products)<br />
                    <strong>Non-Inventory:</strong> Don't track quantities (consumables)<br />
                    <strong>Service:</strong> Services provided (labor, maintenance)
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
                    {editingId ? 'Update Item' : 'Add Item'}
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












