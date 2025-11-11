'use client'

import { useEffect, useState } from 'react'
import { useRouter } from 'next/navigation'
import Sidebar from '@/components/Sidebar'
import { Plus, Edit2, Trash2, X } from 'lucide-react'
import { useToast } from '@/components/Toast'

interface Account {
  id: number
  account_code: string
  account_name: string
  account_type: string
  account_subtype: string
  description: string
  current_balance: number | string
  opening_balance?: number | string
  opening_balance_date?: string
  is_active: boolean
  parent_account_id: number | null
}

// Account types
const ACCOUNT_TYPES = [
  { value: 'asset', label: 'Asset' },
  { value: 'liability', label: 'Liability' },
  { value: 'equity', label: 'Equity' },
  { value: 'income', label: 'Income' },
  { value: 'expense', label: 'Expense' },
  { value: 'cost_of_goods_sold', label: 'Cost of Goods Sold' }
]

// Common account sub-types (simplified list)
const ACCOUNT_SUBTYPES: Record<string, Array<{ value: string; label: string }>> = {
  asset: [
    { value: 'cash_on_hand', label: 'Cash on Hand' },
    { value: 'checking', label: 'Checking' },
    { value: 'savings', label: 'Savings' },
    { value: 'accounts_receivable', label: 'Accounts Receivable' },
    { value: 'inventory', label: 'Inventory' },
    { value: 'prepaid_expenses', label: 'Prepaid Expenses' },
    { value: 'fixed_asset', label: 'Fixed Asset' },
    { value: 'machinery_and_equipment', label: 'Machinery and Equipment' },
    { value: 'vehicles', label: 'Vehicles' },
    { value: 'other_current_asset', label: 'Other Current Asset' }
  ],
  liability: [
    { value: 'accounts_payable', label: 'Accounts Payable' },
    { value: 'credit_card', label: 'Credit Card' },
    { value: 'sales_tax_payable', label: 'Sales Tax Payable' },
    { value: 'payroll_tax_payable', label: 'Payroll Tax Payable' },
    { value: 'loan_payable', label: 'Loan Payable' },
    { value: 'other_current_liability', label: 'Other Current Liability' },
    { value: 'long_term_liability', label: 'Long Term Liability' }
  ],
  equity: [
    { value: 'equity', label: 'Equity' },
    { value: 'owner_equity', label: 'Owner Equity' },
    { value: 'retained_earnings', label: 'Retained Earnings' },
    { value: 'opening_balance_equity', label: 'Opening Balance Equity' }
  ],
  income: [
    { value: 'income', label: 'Income' },
    { value: 'sales_of_product_income', label: 'Sales of Product Income' },
    { value: 'service_fee_income', label: 'Service Fee Income' },
    { value: 'other_income', label: 'Other Income' }
  ],
  expense: [
    { value: 'expense', label: 'Expense' },
    { value: 'utilities', label: 'Utilities' },
    { value: 'rent_or_lease_of_buildings', label: 'Rent or Lease' },
    { value: 'repair_maintenance', label: 'Repair & Maintenance' },
    { value: 'supplies_materials', label: 'Supplies & Materials' },
    { value: 'office_general_administrative_expenses', label: 'Office & Administrative' },
    { value: 'advertising_promotional', label: 'Advertising & Promotional' },
    { value: 'insurance', label: 'Insurance' },
    { value: 'payroll_expenses', label: 'Payroll Expenses' },
    { value: 'other_business_expenses', label: 'Other Business Expenses' }
  ],
  cost_of_goods_sold: [
    { value: 'cost_of_goods_sold', label: 'Cost of Goods Sold' },
    { value: 'supplies_materials_cogs', label: 'Supplies & Materials COGS' },
    { value: 'cost_of_labor_cos', label: 'Cost of Labor COS' }
  ]
}

export default function ChartOfAccountsPage() {
  const router = useRouter()
  const toast = useToast()
  const [accounts, setAccounts] = useState<Account[]>([])
  const [loading, setLoading] = useState(true)
  const [showModal, setShowModal] = useState(false)
  const [showDeleteConfirm, setShowDeleteConfirm] = useState<number | null>(null)
  const [editingAccount, setEditingAccount] = useState<Account | null>(null)
  const [formData, setFormData] = useState({
    account_code: '',
    account_name: '',
    account_type: 'asset' as string,
    account_sub_type: '',
    description: '',
    opening_balance: 0,
    opening_balance_date: new Date().toISOString().split('T')[0],
    is_active: true,
    parent_account_id: null as number | null
  })

  useEffect(() => {
    const token = localStorage.getItem('access_token')
    if (!token) {
      router.push('/login')
      return
    }
    fetchAccounts()
  }, [router])

  const fetchAccounts = async () => {
    try {
      const token = localStorage.getItem('access_token')
      const baseUrl = process.env.NEXT_PUBLIC_API_BASE_URL || 'http://localhost:8000/api'
      const response = await fetch(`${baseUrl}/chart-of-accounts/`, {
        headers: { Authorization: `Bearer ${token}` }
      })
      if (response.ok) {
        const data = await response.json()
        setAccounts(data)
      } else {
        console.error('Failed to load accounts:', response.status)
        toast.error('Failed to load accounts')
      }
    } catch (error) {
      console.error('Error fetching accounts:', error)
      toast.error('Error connecting to server')
    } finally {
      setLoading(false)
    }
  }

  const handleCreate = async (e: React.FormEvent) => {
    e.preventDefault()
    
    if (!formData.account_code || !formData.account_name || !formData.account_sub_type) {
      toast.error('Please fill in all required fields')
      return
    }

    try {
      const token = localStorage.getItem('access_token')
      const baseUrl = process.env.NEXT_PUBLIC_API_BASE_URL || 'http://localhost:8000/api'
      const response = await fetch(`${baseUrl}/chart-of-accounts/`, {
        method: 'POST',
        headers: {
          Authorization: `Bearer ${token}`,
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({
          account_code: formData.account_code,
          account_name: formData.account_name,
          account_type: formData.account_type,
          account_sub_type: formData.account_sub_type,
          description: formData.description || null,
          opening_balance: formData.opening_balance,
          opening_balance_date: formData.opening_balance_date || null,
          parent_account_id: formData.parent_account_id || null,
          is_active: formData.is_active
        })
      })

      if (response.ok) {
        toast.success('Account created successfully!')
        setShowModal(false)
        resetForm()
        fetchAccounts()
      } else {
        const error = await response.json().catch(() => ({ detail: 'Failed to create account' }))
        console.error('Failed to create account:', error)
        toast.error(error.detail || 'Failed to create account')
      }
    } catch (error) {
      console.error('Error creating account:', error)
      toast.error('Error connecting to server')
    }
  }

  const handleEdit = (account: Account) => {
    setEditingAccount(account)
    setFormData({
      account_code: account.account_code,
      account_name: account.account_name,
      account_type: account.account_type,
      account_sub_type: account.account_subtype,
      description: account.description || '',
      opening_balance: Number((account as any).opening_balance || account.current_balance || 0),
      opening_balance_date: (account as any).opening_balance_date
        ? new Date((account as any).opening_balance_date).toISOString().split('T')[0]
        : new Date().toISOString().split('T')[0],
      is_active: account.is_active,
      parent_account_id: account.parent_account_id
    })
    setShowModal(true)
  }

  const handleUpdate = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!editingAccount) return

    try {
      const token = localStorage.getItem('access_token')
      const baseUrl = process.env.NEXT_PUBLIC_API_BASE_URL || 'http://localhost:8000/api'
      const response = await fetch(`${baseUrl}/chart-of-accounts/${editingAccount.id}`, {
        method: 'PUT',
        headers: {
          Authorization: `Bearer ${token}`,
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({
          account_code: formData.account_code,
          account_name: formData.account_name,
          account_type: formData.account_type,
          account_sub_type: formData.account_sub_type,
          description: formData.description || null,
          opening_balance: formData.opening_balance,
          opening_balance_date: formData.opening_balance_date || null,
          parent_account_id: formData.parent_account_id || null,
          is_active: formData.is_active
        })
      })

      if (response.ok) {
        toast.success('Account updated successfully!')
        setShowModal(false)
        setEditingAccount(null)
        resetForm()
        fetchAccounts()
      } else {
        const error = await response.json().catch(() => ({ detail: 'Failed to update account' }))
        console.error('Failed to update account:', error)
        toast.error(error.detail || 'Failed to update account')
      }
    } catch (error) {
      console.error('Error updating account:', error)
      toast.error('Error connecting to server')
    }
  }

  const handleDelete = async (accountId: number) => {
    try {
      const token = localStorage.getItem('access_token')
      const baseUrl = process.env.NEXT_PUBLIC_API_BASE_URL || 'http://localhost:8000/api'
      const response = await fetch(`${baseUrl}/chart-of-accounts/${accountId}`, {
        method: 'DELETE',
        headers: {
          Authorization: `Bearer ${token}`
        }
      })

      if (response.ok || response.status === 204) {
        toast.success('Account deleted successfully!')
        setShowDeleteConfirm(null)
        fetchAccounts()
      } else {
        const error = await response.json().catch(() => ({ detail: 'Failed to delete account' }))
        console.error('Failed to delete account:', error)
        toast.error(error.detail || 'Failed to delete account')
      }
    } catch (error) {
      console.error('Error deleting account:', error)
      toast.error('Error connecting to server')
    }
  }

  const resetForm = () => {
    setFormData({
      account_code: '',
      account_name: '',
      account_type: 'asset',
      account_sub_type: '',
      description: '',
      opening_balance: 0,
      opening_balance_date: new Date().toISOString().split('T')[0],
      is_active: true,
      parent_account_id: null
    })
    setEditingAccount(null)
  }

  const handleCloseModal = () => {
    setShowModal(false)
    resetForm()
  }

  const getAvailableSubTypes = () => {
    return ACCOUNT_SUBTYPES[formData.account_type] || []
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
              <h1 className="text-3xl font-bold text-gray-900">Chart of Accounts</h1>
              <p className="text-gray-600 mt-1">Manage your accounting structure</p>
            </div>
            <button
              onClick={() => {
                resetForm()
                setShowModal(true)
              }}
              className="flex items-center space-x-2 px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors"
            >
              <Plus className="h-5 w-5" />
              <span>New Account</span>
            </button>
          </div>

          <div className="bg-white rounded-lg shadow overflow-hidden">
            <table className="min-w-full divide-y divide-gray-200">
              <thead className="bg-gray-50">
                <tr>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Code</th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Account Name</th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Type</th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Sub-Type</th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Balance</th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Status</th>
                  <th className="px-6 py-3 text-right text-xs font-medium text-gray-500 uppercase">Actions</th>
                </tr>
              </thead>
              <tbody className="bg-white divide-y divide-gray-200">
                {accounts.map((account) => (
                  <tr key={account.id} className="hover:bg-gray-50">
                    <td className="px-6 py-4 whitespace-nowrap text-sm font-medium text-gray-900">
                      {account.account_code}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                      {account.account_name}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-600">
                      {account.account_type}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-600">
                      {account.account_subtype || '-'}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm font-medium text-gray-900">
                      ৳{Number(account.current_balance || 0).toFixed(2)}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap">
                      <span className={`px-2 py-1 text-xs rounded-full ${
                        account.is_active 
                          ? 'bg-green-100 text-green-800' 
                          : 'bg-red-100 text-red-800'
                      }`}>
                        {account.is_active ? 'Active' : 'Inactive'}
                      </span>
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-right text-sm font-medium">
                      <button
                        onClick={() => handleEdit(account)}
                        className="text-blue-600 hover:text-blue-900 mr-3"
                        title="Edit account"
                      >
                        <Edit2 className="h-4 w-4" />
                      </button>
                      <button
                        onClick={() => setShowDeleteConfirm(account.id)}
                        className="text-red-600 hover:text-red-900"
                        title="Delete account"
                      >
                        <Trash2 className="h-4 w-4" />
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
            {accounts.length === 0 && (
              <div className="text-center py-12 text-gray-500">
                No accounts found. Create your first account to get started.
              </div>
            )}
          </div>
        </div>
      </div>

      {/* Delete Confirmation Modal */}
      {showDeleteConfirm && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
          <div className="bg-white rounded-lg p-6 max-w-md w-full">
            <h2 className="text-xl font-bold mb-4">Delete Account</h2>
            <p className="text-gray-600 mb-6">
              Are you sure you want to delete this account? This action cannot be undone.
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
          <div className="bg-white rounded-lg p-8 max-w-2xl w-full max-h-[90vh] overflow-y-auto my-8">
            <div className="flex justify-between items-center mb-6">
              <h2 className="text-2xl font-bold">
                {editingAccount ? 'Edit Account' : 'New Account'}
              </h2>
              <button
                onClick={handleCloseModal}
                className="text-gray-400 hover:text-gray-600"
              >
                <X className="h-6 w-6" />
              </button>
            </div>

            <form onSubmit={editingAccount ? handleUpdate : handleCreate}>
              <div className="grid grid-cols-2 gap-4 mb-4">
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    Account Code *
                  </label>
                  <input
                    type="text"
                    required
                    value={formData.account_code}
                    onChange={(e) => setFormData({ ...formData, account_code: e.target.value })}
                    className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500"
                    placeholder="e.g., 1000, 2000"
                  />
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    Account Name *
                  </label>
                  <input
                    type="text"
                    required
                    value={formData.account_name}
                    onChange={(e) => setFormData({ ...formData, account_name: e.target.value })}
                    className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500"
                    placeholder="e.g., Cash, Accounts Payable"
                  />
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    Account Type *
                  </label>
                  <select
                    required
                    value={formData.account_type}
                    onChange={(e) => {
                      setFormData({ ...formData, account_type: e.target.value, account_sub_type: '' })
                    }}
                    className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500"
                  >
                    {ACCOUNT_TYPES.map((type) => (
                      <option key={type.value} value={type.value}>
                        {type.label}
                      </option>
                    ))}
                  </select>
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    Account Sub-Type *
                  </label>
                  <select
                    required
                    value={formData.account_sub_type}
                    onChange={(e) => setFormData({ ...formData, account_sub_type: e.target.value })}
                    className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500"
                  >
                    <option value="">Select Sub-Type</option>
                    {getAvailableSubTypes().map((subtype) => (
                      <option key={subtype.value} value={subtype.value}>
                        {subtype.label}
                      </option>
                    ))}
                  </select>
                </div>
                <div className="col-span-2">
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    Description
                  </label>
                  <textarea
                    value={formData.description}
                    onChange={(e) => setFormData({ ...formData, description: e.target.value })}
                    rows={2}
                    className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500"
                    placeholder="Optional description"
                  />
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    Opening Balance ৳
                  </label>
                  <input
                    type="number"
                    step="0.01"
                    value={formData.opening_balance}
                    onChange={(e) => setFormData({ ...formData, opening_balance: parseFloat(e.target.value) || 0 })}
                    className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500"
                    placeholder="0.00"
                  />
                  <p className="mt-1 text-xs text-gray-500">
                    Starting balance for this account
                  </p>
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    As of Date *
                  </label>
                  <input
                    type="date"
                    required
                    value={formData.opening_balance_date}
                    onChange={(e) => setFormData({ ...formData, opening_balance_date: e.target.value })}
                    className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500"
                  />
                  <p className="mt-1 text-xs text-gray-500">
                    Date of the opening balance
                  </p>
                </div>
                <div className="col-span-2">
                  <label className="flex items-center space-x-2">
                    <input
                      type="checkbox"
                      checked={formData.is_active}
                      onChange={(e) => setFormData({ ...formData, is_active: e.target.checked })}
                      className="w-4 h-4 text-blue-600 border-gray-300 rounded focus:ring-blue-500"
                    />
                    <span className="text-sm font-medium text-gray-700">Active</span>
                  </label>
                </div>
              </div>
              <div className="flex justify-end space-x-3 mt-6">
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
                  {editingAccount ? 'Update Account' : 'Create Account'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  )
}
