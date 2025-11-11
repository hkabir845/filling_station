'use client'

import { useState, useEffect } from 'react'
import { useRouter } from 'next/navigation'
import Sidebar from '@/components/Sidebar'
import { Plus, Edit, Trash2, Search, X, PlusCircle } from 'lucide-react'
import { useToast } from '@/components/Toast'

interface BillLineItem {
  id?: number
  line_number: number
  description?: string
  item_id?: number
  expense_account_id?: number
  quantity: number
  unit_cost: number
  amount: number
  tax_amount: number
}

interface Bill {
  id: number
  bill_number: string
  vendor_id: number
  vendor_name?: string
  vendor_number?: string
  bill_date: string
  due_date?: string
  vendor_reference?: string
  memo?: string
  status: string
  subtotal: number
  tax_amount: number
  total_amount: number
  amount_paid: number
  balance_due: number
  created_at: string
  updated_at: string
  lines: BillLineItem[]
}

interface Vendor {
  id: number
  vendor_number: string
  display_name: string
  is_active: boolean
}

interface Item {
  id: number
  item_number: string
  name: string
  cost: number
  unit: string
}

interface ExpenseAccount {
  id: number
  account_code: string
  account_name: string
  account_type: string
}

export default function BillsPage() {
  const router = useRouter()
  const toast = useToast()
  const [bills, setBills] = useState<Bill[]>([])
  const [vendors, setVendors] = useState<Vendor[]>([])
  const [items, setItems] = useState<Item[]>([])
  const [expenseAccounts, setExpenseAccounts] = useState<ExpenseAccount[]>([])
  const [loading, setLoading] = useState(true)
  const [searchTerm, setSearchTerm] = useState('')
  const [statusFilter, setStatusFilter] = useState<string>('')
  const [showModal, setShowModal] = useState(false)
  const [editingBill, setEditingBill] = useState<Bill | null>(null)
  const [showDeleteConfirm, setShowDeleteConfirm] = useState<number | null>(null)
  const [formData, setFormData] = useState({
    vendor_id: 0,
    bill_date: new Date().toISOString().split('T')[0],
    due_date: '',
    vendor_reference: '',
    memo: '',
    lines: [] as BillLineItem[]
  })

  useEffect(() => {
    const token = localStorage.getItem('access_token')
    if (!token) {
      router.push('/login')
      return
    }
    fetchData()
  }, [router, statusFilter])

  // Fetch vendors when modal opens if not already loaded
  useEffect(() => {
    if (showModal && vendors.length === 0 && !loading) {
      const fetchVendorsOnly = async () => {
        try {
          const token = localStorage.getItem('access_token')
          const baseUrl = process.env.NEXT_PUBLIC_API_BASE_URL || 'http://localhost:8000/api'
          const response = await fetch(`${baseUrl}/vendors/`, {
            headers: { Authorization: `Bearer ${token}` }
          })
          if (response.ok) {
            const vendorsData = await response.json()
            console.log('✅ Vendors loaded on modal open:', vendorsData.length)
            setVendors(vendorsData.filter((v: Vendor) => v.is_active))
          } else {
            console.error('❌ Failed to load vendors:', response.status)
            toast.error('Failed to load vendors')
          }
        } catch (error) {
          console.error('❌ Error fetching vendors:', error)
        }
      }
      fetchVendorsOnly()
    }
  }, [showModal, vendors.length, loading])

  const fetchData = async () => {
    try {
      const token = localStorage.getItem('access_token')
      const baseUrl = process.env.NEXT_PUBLIC_API_BASE_URL || 'http://localhost:8000/api'

      const [billsRes, vendorsRes, itemsRes, accountsRes] = await Promise.allSettled([
        fetch(`${baseUrl}/bills/?status_filter=${statusFilter || ''}`, {
          headers: { Authorization: `Bearer ${token}` }
        }),
        fetch(`${baseUrl}/vendors/`, {
          headers: { Authorization: `Bearer ${token}` }
        }),
        fetch(`${baseUrl}/items/`, {
          headers: { Authorization: `Bearer ${token}` }
        }),
        fetch(`${baseUrl}/chart-of-accounts/`, {
          headers: { Authorization: `Bearer ${token}` }
        })
      ])

      if (billsRes.status === 'fulfilled' && billsRes.value.ok) {
        const billsData = await billsRes.value.json()
        setBills(billsData)
      } else {
        console.error('Failed to load bills:', billsRes.status === 'fulfilled' ? billsRes.value.status : 'error')
        toast.error('Failed to load bills')
      }

      if (vendorsRes.status === 'fulfilled' && vendorsRes.value.ok) {
        const vendorsData = await vendorsRes.value.json()
        console.log('✅ Vendors loaded:', vendorsData.length)
        const activeVendors = vendorsData.filter((v: Vendor) => v.is_active)
        console.log('✅ Active vendors:', activeVendors.length)
        setVendors(activeVendors)
      } else {
        const errorMsg = vendorsRes.status === 'fulfilled' 
          ? `Failed to load vendors: ${vendorsRes.value.status}` 
          : 'Failed to fetch vendors'
        console.error('❌', errorMsg)
        if (vendorsRes.status === 'fulfilled' && !vendorsRes.value.ok) {
          const errorText = await vendorsRes.value.text().catch(() => '')
          console.error('❌ Vendor API error:', errorText)
        }
        toast.error('Failed to load vendors')
      }

      if (itemsRes.status === 'fulfilled' && itemsRes.value.ok) {
        const itemsData = await itemsRes.value.json()
        setItems(itemsData)
      }

      if (accountsRes.status === 'fulfilled' && accountsRes.value.ok) {
        const accountsData = await accountsRes.value.json()
        // Filter for expense accounts
        setExpenseAccounts(accountsData.filter((acc: ExpenseAccount) => 
          acc.account_type.toLowerCase() === 'expense'
        ))
      }
    } catch (error) {
      console.error('Error fetching data:', error)
      toast.error('Error connecting to server')
    } finally {
      setLoading(false)
    }
  }

  const calculateLineAmount = (quantity: number, unitCost: number) => {
    return quantity * unitCost
  }

  const calculateTotals = () => {
    const subtotal = formData.lines.reduce((sum, line) => sum + (line.amount || 0), 0)
    const taxAmount = formData.lines.reduce((sum, line) => sum + (line.tax_amount || 0), 0)
    const total = subtotal + taxAmount
    return { subtotal, taxAmount, total }
  }

  const handleAddLine = () => {
    setFormData({
      ...formData,
      lines: [
        ...formData.lines,
        {
          line_number: formData.lines.length + 1,
          description: '',
          quantity: 1,
          unit_cost: 0,
          amount: 0,
          tax_amount: 0
        }
      ]
    })
  }

  const handleRemoveLine = (index: number) => {
    const newLines = formData.lines.filter((_, i) => i !== index)
      .map((line, i) => ({ ...line, line_number: i + 1 }))
    setFormData({ ...formData, lines: newLines })
  }

  const handleLineChange = (index: number, field: string, value: any) => {
    const newLines = [...formData.lines]
    newLines[index] = { ...newLines[index], [field]: value }
    
    if (field === 'quantity' || field === 'unit_cost') {
      const quantity = field === 'quantity' ? parseFloat(value) || 0 : newLines[index].quantity
      const unitCost = field === 'unit_cost' ? parseFloat(value) || 0 : newLines[index].unit_cost
      newLines[index].amount = calculateLineAmount(quantity, unitCost)
    }
    
    setFormData({ ...formData, lines: newLines })
  }

  const handleCreate = async (e: React.FormEvent) => {
    e.preventDefault()
    
    if (!formData.vendor_id) {
      toast.error('Please select a vendor')
      return
    }

    if (formData.lines.length === 0) {
      toast.error('Please add at least one line item')
      return
    }

    try {
      const token = localStorage.getItem('access_token')
      const baseUrl = process.env.NEXT_PUBLIC_API_BASE_URL || 'http://localhost:8000/api'
      const { subtotal, taxAmount, total } = calculateTotals()

      const response = await fetch(`${baseUrl}/bills/`, {
        method: 'POST',
        headers: {
          Authorization: `Bearer ${token}`,
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({
          vendor_id: formData.vendor_id,
          bill_date: formData.bill_date,
          due_date: formData.due_date || null,
          vendor_reference: formData.vendor_reference || null,
          memo: formData.memo || null,
          subtotal: subtotal,
          tax_amount: taxAmount,
          total_amount: total,
          lines: formData.lines.map((line, idx) => ({
            line_number: idx + 1,
            description: line.description || null,
            item_id: line.item_id || null,
            expense_account_id: line.expense_account_id || null,
            quantity: line.quantity,
            unit_cost: line.unit_cost,
            amount: line.amount,
            tax_amount: line.tax_amount || 0
          }))
        })
      })

      if (response.ok) {
        toast.success('Bill created successfully!')
        setShowModal(false)
        resetForm()
        fetchData()
      } else {
        const error = await response.json().catch(() => ({ detail: 'Failed to create bill' }))
        console.error('Failed to create bill:', error)
        toast.error(error.detail || 'Failed to create bill')
      }
    } catch (error) {
      console.error('Error creating bill:', error)
      toast.error('Error connecting to server')
    }
  }

  const handleEdit = (bill: Bill) => {
    setEditingBill(bill)
    setFormData({
      vendor_id: bill.vendor_id,
      bill_date: bill.bill_date.split('T')[0],
      due_date: bill.due_date ? bill.due_date.split('T')[0] : '',
      vendor_reference: bill.vendor_reference || '',
      memo: bill.memo || '',
      lines: bill.lines.map(line => ({
        id: line.id,
        line_number: line.line_number,
        description: line.description || '',
        item_id: line.item_id || undefined,
        expense_account_id: line.expense_account_id || undefined,
        quantity: Number(line.quantity),
        unit_cost: Number(line.unit_cost),
        amount: Number(line.amount),
        tax_amount: Number(line.tax_amount || 0)
      }))
    })
    setShowModal(true)
  }

  const handleUpdate = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!editingBill) return

    try {
      const token = localStorage.getItem('access_token')
      const baseUrl = process.env.NEXT_PUBLIC_API_BASE_URL || 'http://localhost:8000/api'
      const { subtotal, taxAmount, total } = calculateTotals()

      const response = await fetch(`${baseUrl}/bills/${editingBill.id}`, {
        method: 'PUT',
        headers: {
          Authorization: `Bearer ${token}`,
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({
          vendor_id: formData.vendor_id,
          bill_date: formData.bill_date,
          due_date: formData.due_date || null,
          vendor_reference: formData.vendor_reference || null,
          memo: formData.memo || null,
          subtotal: subtotal,
          tax_amount: taxAmount,
          total_amount: total,
          lines: formData.lines.map((line, idx) => ({
            line_number: idx + 1,
            description: line.description || null,
            item_id: line.item_id || null,
            expense_account_id: line.expense_account_id || null,
            quantity: line.quantity,
            unit_cost: line.unit_cost,
            amount: line.amount,
            tax_amount: line.tax_amount || 0
          }))
        })
      })

      if (response.ok) {
        toast.success('Bill updated successfully!')
        setShowModal(false)
        setEditingBill(null)
        resetForm()
        fetchData()
      } else {
        const error = await response.json().catch(() => ({ detail: 'Failed to update bill' }))
        console.error('Failed to update bill:', error)
        toast.error(error.detail || 'Failed to update bill')
      }
    } catch (error) {
      console.error('Error updating bill:', error)
      toast.error('Error connecting to server')
    }
  }

  const handleDelete = async (billId: number) => {
    try {
      const token = localStorage.getItem('access_token')
      const baseUrl = process.env.NEXT_PUBLIC_API_BASE_URL || 'http://localhost:8000/api'
      const response = await fetch(`${baseUrl}/bills/${billId}`, {
        method: 'DELETE',
        headers: {
          Authorization: `Bearer ${token}`
        }
      })

      if (response.ok || response.status === 204) {
        toast.success('Bill deleted successfully!')
        setShowDeleteConfirm(null)
        fetchData()
      } else {
        const error = await response.json().catch(() => ({ detail: 'Failed to delete bill' }))
        console.error('Failed to delete bill:', error)
        toast.error(error.detail || 'Failed to delete bill')
      }
    } catch (error) {
      console.error('Error deleting bill:', error)
      toast.error('Error connecting to server')
    }
  }

  const resetForm = () => {
    setFormData({
      vendor_id: 0,
      bill_date: new Date().toISOString().split('T')[0],
      due_date: '',
      vendor_reference: '',
      memo: '',
      lines: []
    })
    setEditingBill(null)
  }

  const handleCloseModal = () => {
    setShowModal(false)
    resetForm()
  }

  const getStatusColor = (status: string) => {
    switch (status.toLowerCase()) {
      case 'open':
        return 'bg-blue-100 text-blue-800'
      case 'paid':
        return 'bg-green-100 text-green-800'
      case 'partially_paid':
        return 'bg-yellow-100 text-yellow-800'
      case 'overdue':
        return 'bg-red-100 text-red-800'
      case 'draft':
        return 'bg-gray-100 text-gray-800'
      case 'void':
        return 'bg-gray-100 text-gray-600'
      default:
        return 'bg-gray-100 text-gray-800'
    }
  }

  const filteredBills = bills.filter(bill =>
    bill.bill_number.toLowerCase().includes(searchTerm.toLowerCase()) ||
    bill.vendor_name?.toLowerCase().includes(searchTerm.toLowerCase()) ||
    bill.vendor_reference?.toLowerCase().includes(searchTerm.toLowerCase())
  )

  const { subtotal, taxAmount, total } = calculateTotals()

  return (
    <div className="flex h-screen bg-gray-100">
      <Sidebar />
      <div className="flex-1 overflow-auto p-8">
        <div className="mb-6">
          <h1 className="text-3xl font-bold text-gray-900">Bills (Accounts Payable)</h1>
          <p className="text-gray-600 mt-1">Track vendor bills and manage accounts payable</p>
        </div>

        <div className="flex items-center justify-between mb-6">
          <div className="flex items-center space-x-4 flex-1">
            <div className="relative flex-1 max-w-md">
              <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 text-gray-400 h-5 w-5" />
              <input
                type="text"
                placeholder="Search bills..."
                value={searchTerm}
                onChange={(e) => setSearchTerm(e.target.value)}
                className="w-full pl-10 pr-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
              />
            </div>
            <select
              value={statusFilter}
              onChange={(e) => setStatusFilter(e.target.value)}
              className="px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500"
            >
              <option value="">All Status</option>
              <option value="draft">Draft</option>
              <option value="open">Open</option>
              <option value="paid">Paid</option>
              <option value="partially_paid">Partially Paid</option>
              <option value="overdue">Overdue</option>
            </select>
          </div>
          <button
            onClick={() => setShowModal(true)}
            className="ml-4 flex items-center space-x-2 px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors"
          >
            <Plus className="h-5 w-5" />
            <span>Add Bill</span>
          </button>
        </div>

        {loading ? (
          <div className="flex justify-center items-center h-64">
            <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600"></div>
          </div>
        ) : (
          <div className="bg-white rounded-lg shadow overflow-hidden">
            <table className="min-w-full divide-y divide-gray-200">
              <thead className="bg-gray-50">
                <tr>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                    Bill #
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                    Vendor
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                    Bill Date
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                    Due Date
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                    Total
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                    Balance
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                    Status
                  </th>
                  <th className="px-6 py-3 text-right text-xs font-medium text-gray-500 uppercase tracking-wider">
                    Actions
                  </th>
                </tr>
              </thead>
              <tbody className="bg-white divide-y divide-gray-200">
                {filteredBills.map((bill) => (
                  <tr key={bill.id} className="hover:bg-gray-50">
                    <td className="px-6 py-4 whitespace-nowrap text-sm font-medium text-gray-900">
                      {bill.bill_number}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                      {bill.vendor_name}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-600">
                      {new Date(bill.bill_date).toLocaleDateString()}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-600">
                      {bill.due_date ? new Date(bill.due_date).toLocaleDateString() : '-'}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                      ৳{Number(bill.total_amount).toFixed(2)}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                      ৳{Number(bill.balance_due).toFixed(2)}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap">
                      <span className={`px-2 py-1 inline-flex text-xs leading-5 font-semibold rounded-full ${getStatusColor(bill.status)}`}>
                        {bill.status.replace('_', ' ').toUpperCase()}
                      </span>
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-right text-sm font-medium">
                      <button 
                        onClick={() => handleEdit(bill)}
                        className="text-blue-600 hover:text-blue-900 mr-3"
                        title="Edit bill"
                      >
                        <Edit className="h-4 w-4" />
                      </button>
                      <button 
                        onClick={() => setShowDeleteConfirm(bill.id)}
                        className="text-red-600 hover:text-red-900"
                        title="Delete bill"
                      >
                        <Trash2 className="h-4 w-4" />
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
            {filteredBills.length === 0 && (
              <div className="text-center py-12 text-gray-500">
                <p>No bills found</p>
              </div>
            )}
          </div>
        )}

        {/* Delete Confirmation Modal */}
        {showDeleteConfirm && (
          <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
            <div className="bg-white rounded-lg p-6 max-w-md w-full">
              <h2 className="text-xl font-bold mb-4">Delete Bill</h2>
              <p className="text-gray-600 mb-6">
                Are you sure you want to delete this bill? This action cannot be undone.
              </p>
              <div className="flex justify-end space-x-3">
                <button
                  onClick={() => setShowDeleteConfirm(null)}
                  className="px-4 py-2 border border-gray-300 rounded-lg hover:bg-gray-50"
                >
                  Cancel
                </button>
                <button
                  onClick={() => handleDelete(showDeleteConfirm)}
                  className="px-4 py-2 bg-red-600 text-white rounded-lg hover:bg-red-700"
                >
                  Delete
                </button>
              </div>
            </div>
          </div>
        )}

        {/* Create/Edit Modal */}
        {showModal && (
          <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 overflow-y-auto">
            <div className="bg-white rounded-lg p-8 max-w-5xl w-full max-h-[90vh] overflow-y-auto my-8">
              <div className="flex justify-between items-center mb-6">
                <h2 className="text-2xl font-bold">
                  {editingBill ? 'Edit Bill' : 'Add New Bill'}
                </h2>
                <button
                  onClick={handleCloseModal}
                  className="text-gray-400 hover:text-gray-600"
                >
                  <X className="h-6 w-6" />
                </button>
              </div>

              <form onSubmit={editingBill ? handleUpdate : handleCreate}>
                <div className="grid grid-cols-2 gap-4 mb-6">
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      Vendor *
                    </label>
                    <select
                      required
                      value={formData.vendor_id}
                      onChange={(e) => setFormData({ ...formData, vendor_id: parseInt(e.target.value) })}
                      className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500"
                    >
                      <option value="0">Select Vendor</option>
                      {vendors.length === 0 ? (
                        <option value="0" disabled>No active vendors available</option>
                      ) : (
                        vendors.map((vendor) => (
                          <option key={vendor.id} value={vendor.id}>
                            {vendor.display_name} ({vendor.vendor_number})
                          </option>
                        ))
                      )}
                    </select>
                    {vendors.length === 0 && (
                      <p className="mt-1 text-xs text-red-600">
                        No active vendors found. Please create a vendor first or check if vendors are active.
                      </p>
                    )}
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      Bill Date *
                    </label>
                    <input
                      type="date"
                      required
                      value={formData.bill_date}
                      onChange={(e) => setFormData({ ...formData, bill_date: e.target.value })}
                      className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500"
                    />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      Due Date
                    </label>
                    <input
                      type="date"
                      value={formData.due_date}
                      onChange={(e) => setFormData({ ...formData, due_date: e.target.value })}
                      className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500"
                    />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      Vendor Reference
                    </label>
                    <input
                      type="text"
                      value={formData.vendor_reference}
                      onChange={(e) => setFormData({ ...formData, vendor_reference: e.target.value })}
                      placeholder="Vendor invoice number"
                      className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500"
                    />
                  </div>
                  <div className="col-span-2">
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      Memo/Notes
                    </label>
                    <textarea
                      value={formData.memo}
                      onChange={(e) => setFormData({ ...formData, memo: e.target.value })}
                      rows={2}
                      className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500"
                    />
                  </div>
                </div>

                {/* Line Items */}
                <div className="mb-6">
                  <div className="flex justify-between items-center mb-4">
                    <h3 className="text-lg font-semibold">Line Items</h3>
                    <button
                      type="button"
                      onClick={handleAddLine}
                      className="flex items-center space-x-1 px-3 py-1 text-sm bg-blue-600 text-white rounded-lg hover:bg-blue-700"
                    >
                      <PlusCircle className="h-4 w-4" />
                      <span>Add Line</span>
                    </button>
                  </div>

                  <div className="space-y-3">
                    {formData.lines.map((line, index) => (
                      <div key={index} className="grid grid-cols-12 gap-2 p-3 border border-gray-200 rounded-lg">
                        <div className="col-span-12 md:col-span-3">
                          <label className="block text-xs font-medium text-gray-700 mb-1">Item/Account</label>
                          <select
                            value={line.item_id || line.expense_account_id || ''}
                            onChange={(e) => {
                              const value = parseInt(e.target.value)
                              if (e.target.selectedOptions[0].dataset.type === 'item') {
                                handleLineChange(index, 'item_id', value)
                                handleLineChange(index, 'expense_account_id', undefined)
                                const item = items.find(i => i.id === value)
                                if (item) {
                                  handleLineChange(index, 'unit_cost', item.cost)
                                  handleLineChange(index, 'description', item.name)
                                }
                              } else {
                                handleLineChange(index, 'expense_account_id', value)
                                handleLineChange(index, 'item_id', undefined)
                                const account = expenseAccounts.find(a => a.id === value)
                                if (account) {
                                  handleLineChange(index, 'description', account.account_name)
                                }
                              }
                            }}
                            className="w-full px-2 py-1 text-sm border border-gray-300 rounded focus:ring-1 focus:ring-blue-500"
                          >
                            <option value="">Select...</option>
                            <optgroup label="Items">
                              {items.map((item) => (
                                <option key={`item-${item.id}`} value={item.id} data-type="item">
                                  {item.name} ({item.item_number})
                                </option>
                              ))}
                            </optgroup>
                            <optgroup label="Expense Accounts">
                              {expenseAccounts.map((account) => (
                                <option key={`acc-${account.id}`} value={account.id} data-type="account">
                                  {account.account_name} ({account.account_code})
                                </option>
                              ))}
                            </optgroup>
                          </select>
                        </div>
                        <div className="col-span-12 md:col-span-4">
                          <label className="block text-xs font-medium text-gray-700 mb-1">Description</label>
                          <input
                            type="text"
                            value={line.description || ''}
                            onChange={(e) => handleLineChange(index, 'description', e.target.value)}
                            className="w-full px-2 py-1 text-sm border border-gray-300 rounded focus:ring-1 focus:ring-blue-500"
                          />
                        </div>
                        <div className="col-span-4 md:col-span-1">
                          <label className="block text-xs font-medium text-gray-700 mb-1">Qty</label>
                          <input
                            type="number"
                            step="0.01"
                            value={line.quantity}
                            onChange={(e) => handleLineChange(index, 'quantity', parseFloat(e.target.value) || 0)}
                            className="w-full px-2 py-1 text-sm border border-gray-300 rounded focus:ring-1 focus:ring-blue-500"
                          />
                        </div>
                        <div className="col-span-4 md:col-span-1">
                          <label className="block text-xs font-medium text-gray-700 mb-1">Rate</label>
                          <input
                            type="number"
                            step="0.01"
                            value={line.unit_cost}
                            onChange={(e) => handleLineChange(index, 'unit_cost', parseFloat(e.target.value) || 0)}
                            className="w-full px-2 py-1 text-sm border border-gray-300 rounded focus:ring-1 focus:ring-blue-500"
                          />
                        </div>
                        <div className="col-span-4 md:col-span-1">
                          <label className="block text-xs font-medium text-gray-700 mb-1">Tax</label>
                          <input
                            type="number"
                            step="0.01"
                            value={line.tax_amount}
                            onChange={(e) => handleLineChange(index, 'tax_amount', parseFloat(e.target.value) || 0)}
                            className="w-full px-2 py-1 text-sm border border-gray-300 rounded focus:ring-1 focus:ring-blue-500"
                          />
                        </div>
                        <div className="col-span-8 md:col-span-1">
                          <label className="block text-xs font-medium text-gray-700 mb-1">Amount</label>
                          <input
                            type="number"
                            step="0.01"
                            value={line.amount.toFixed(2)}
                            readOnly
                            className="w-full px-2 py-1 text-sm border border-gray-300 rounded bg-gray-50"
                          />
                        </div>
                        <div className="col-span-4 md:col-span-1 flex items-end">
                          <button
                            type="button"
                            onClick={() => handleRemoveLine(index)}
                            className="w-full px-2 py-1 text-sm text-red-600 hover:bg-red-50 rounded"
                          >
                            <X className="h-4 w-4 mx-auto" />
                          </button>
                        </div>
                      </div>
                    ))}
                  </div>

                  {formData.lines.length === 0 && (
                    <div className="text-center py-8 text-gray-500 border border-dashed border-gray-300 rounded-lg">
                      <p>No line items. Click "Add Line" to add items or expense accounts.</p>
                    </div>
                  )}
                </div>

                {/* Totals */}
                <div className="border-t pt-4 mb-6">
                  <div className="flex justify-end">
                    <div className="w-64 space-y-2">
                      <div className="flex justify-between text-sm">
                        <span className="text-gray-600">Subtotal:</span>
                        <span className="font-medium">৳{subtotal.toFixed(2)}</span>
                      </div>
                      <div className="flex justify-between text-sm">
                        <span className="text-gray-600">Tax:</span>
                        <span className="font-medium">৳{taxAmount.toFixed(2)}</span>
                      </div>
                      <div className="flex justify-between text-lg font-bold border-t pt-2">
                        <span>Total:</span>
                        <span>৳{total.toFixed(2)}</span>
                      </div>
                    </div>
                  </div>
                </div>

                <div className="flex justify-end space-x-3">
                  <button
                    type="button"
                    onClick={handleCloseModal}
                    className="px-4 py-2 border border-gray-300 rounded-lg hover:bg-gray-50"
                  >
                    Cancel
                  </button>
                  <button
                    type="submit"
                    className="px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700"
                  >
                    {editingBill ? 'Update Bill' : 'Create Bill'}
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
