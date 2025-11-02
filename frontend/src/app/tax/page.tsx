'use client'

import { useEffect, useState } from 'react'
import { useRouter } from 'next/navigation'
import Sidebar from '@/components/Sidebar'
import { Plus, Edit2, Trash2 } from 'lucide-react'

interface TaxCode {
  id: number
  tax_name: string
  tax_type: string
  tax_rate: number
  description: string
  is_active: boolean
}

export default function TaxPage() {
  const router = useRouter()
  const [taxCodes, setTaxCodes] = useState<TaxCode[]>([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    const token = localStorage.getItem('access_token')
    if (!token) {
      router.push('/login')
      return
    }
    fetchTaxCodes()
  }, [router])

  const fetchTaxCodes = async () => {
    try {
      const token = localStorage.getItem('access_token')
      const response = await fetch('http://localhost:8000/api/tax', {
        headers: { Authorization: `Bearer ${token}` }
      })
      if (response.ok) {
        const data = await response.json()
        setTaxCodes(data)
      }
    } catch (error) {
      console.error('Error fetching tax codes:', error)
    } finally {
      setLoading(false)
    }
  }

  const handleDelete = async (id: number) => {
    if (!confirm('Are you sure you want to delete this tax code?')) return

    try {
      const token = localStorage.getItem('access_token')
      const response = await fetch(`http://localhost:8000/api/tax/${id}`, {
        method: 'DELETE',
        headers: { Authorization: `Bearer ${token}` }
      })
      if (response.ok) {
        fetchTaxCodes()
      }
    } catch (error) {
      console.error('Error deleting tax code:', error)
    }
  }

  if (loading) {
    return (
      <div className="flex min-h-screen items-center justify-center">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600"></div>
      </div>
    )
  }

  return (
    <div className="flex h-screen bg-gray-100">
      <Sidebar />
      <div className="flex-1 overflow-auto">
        <div className="p-8">
          <div className="flex items-center justify-between mb-8">
            <div>
              <h1 className="text-3xl font-bold text-gray-900">Tax Management</h1>
              <p className="text-gray-600 mt-1">Manage tax codes and rates</p>
            </div>
            <button className="flex items-center space-x-2 px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700">
              <Plus className="h-5 w-5" />
              <span>New Tax Code</span>
            </button>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {taxCodes.map((tax) => (
              <div key={tax.id} className="bg-white rounded-lg shadow p-6">
                <div className="flex items-center justify-between mb-4">
                  <h3 className="text-lg font-semibold text-gray-900">{tax.tax_name}</h3>
                  <span className={`px-2 py-1 text-xs rounded-full ${
                    tax.is_active 
                      ? 'bg-green-100 text-green-800' 
                      : 'bg-red-100 text-red-800'
                  }`}>
                    {tax.is_active ? 'Active' : 'Inactive'}
                  </span>
                </div>
                
                <div className="space-y-2 mb-4">
                  <p className="text-sm text-gray-600">
                    <span className="font-medium">Type:</span> {tax.tax_type}
                  </p>
                  <p className="text-sm text-gray-600">
                    <span className="font-medium">Rate:</span> {tax.tax_rate}%
                  </p>
                  {tax.description && (
                    <p className="text-sm text-gray-600">
                      {tax.description}
                    </p>
                  )}
                  <div className="mt-4 p-3 bg-blue-50 rounded-lg">
                    <p className="text-xs text-gray-600">Effective Tax Rate</p>
                    <p className="text-2xl font-bold text-blue-600">{tax.tax_rate}%</p>
                  </div>
                </div>
                
                <div className="flex items-center justify-end space-x-2 pt-4 border-t">
                  <button className="p-2 text-blue-600 hover:bg-blue-50 rounded">
                    <Edit2 className="h-4 w-4" />
                  </button>
                  <button 
                    onClick={() => handleDelete(tax.id)}
                    className="p-2 text-red-600 hover:bg-red-50 rounded"
                  >
                    <Trash2 className="h-4 w-4" />
                  </button>
                </div>
              </div>
            ))}
          </div>

          {taxCodes.length === 0 && (
            <div className="bg-white rounded-lg shadow p-12 text-center">
              <p className="text-gray-500">No tax codes found. Create your first tax code to get started.</p>
            </div>
          )}
        </div>
      </div>
    </div>
  )
}

