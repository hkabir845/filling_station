'use client'

import { useEffect, useState } from 'react'
import { useRouter } from 'next/navigation'
import Sidebar from '@/components/Sidebar'
import { Plus, Edit2, Trash2, X, Eye, CheckCircle, XCircle, AlertCircle } from 'lucide-react'
import { useToast } from '@/components/Toast'

interface JournalEntryLine {
  id?: number
  line_number: number
  description?: string
  debit_account_id?: number | null
  credit_account_id?: number | null
  amount: number
  debit_account_name?: string
  credit_account_name?: string
  debit_account_code?: string
  credit_account_code?: string
}

interface JournalEntry {
  id: number
  entry_number: string
  entry_date: string
  reference?: string
  description?: string
  total_debit: number | string
  total_credit: number | string
  is_posted: boolean
  created_by?: number
  created_at: string
  updated_at: string
  lines: JournalEntryLine[]
}

interface Account {
  id: number
  account_code: string
  account_name: string
  account_type: string
}

export default function JournalEntriesPage() {
  const router = useRouter()
  const toast = useToast()
  const [entries, setEntries] = useState<JournalEntry[]>([])
  const [accounts, setAccounts] = useState<Account[]>([])
  const [loading, setLoading] = useState(true)
  const [showModal, setShowModal] = useState(false)
  const [showViewModal, setShowViewModal] = useState(false)
  const [showDeleteConfirm, setShowDeleteConfirm] = useState<number | null>(null)
  const [editingEntry, setEditingEntry] = useState<JournalEntry | null>(null)
  const [viewingEntry, setViewingEntry] = useState<JournalEntry | null>(null)
  const [formData, setFormData] = useState({
    entry_date: new Date().toISOString().split('T')[0],
    reference: '',
    description: '',
    lines: [
      { line_number: 1, description: '', debit_account_id: null, credit_account_id: null, amount: 0 },
      { line_number: 2, description: '', debit_account_id: null, credit_account_id: null, amount: 0 }
    ] as Omit<JournalEntryLine, 'id' | 'debit_account_name' | 'credit_account_name' | 'debit_account_code' | 'credit_account_code'>[]
  })

  useEffect(() => {
    const token = localStorage.getItem('access_token')
    if (!token) {
      router.push('/login')
      return
    }
    fetchData()
  }, [router])

  const fetchData = async () => {
    try {
      const token = localStorage.getItem('access_token')
      if (!token) {
        router.push('/login')
        return
      }
      
      const baseUrl = process.env.NEXT_PUBLIC_API_BASE_URL || 'http://localhost:8000/api'

      const [entriesRes, accountsRes] = await Promise.allSettled([
        fetch(`${baseUrl}/journal-entries/`, {
          method: 'GET',
          headers: { 
            Authorization: `Bearer ${token}`,
            'Content-Type': 'application/json',
            'Accept': 'application/json'
          },
          mode: 'cors',
          credentials: 'omit'
        }),
        fetch(`${baseUrl}/chart-of-accounts/`, {
          method: 'GET',
          headers: { 
            Authorization: `Bearer ${token}`,
            'Content-Type': 'application/json',
            'Accept': 'application/json'
          },
          mode: 'cors',
          credentials: 'omit'
        })
      ])

      if (entriesRes.status === 'fulfilled') {
        if (entriesRes.value.status === 401) {
          localStorage.removeItem('access_token')
          router.push('/login')
          toast.error('Session expired. Please login again.')
          return
        }
        if (entriesRes.value.ok) {
          const entriesData = await entriesRes.value.json()
          setEntries(entriesData)
        } else {
          const errorText = await entriesRes.value.text()
          console.error('Failed to load journal entries:', entriesRes.value.status, errorText)
          toast.error(`Failed to load journal entries: ${entriesRes.value.status}`)
        }
      } else {
        console.error('Failed to load journal entries:', entriesRes.reason)
        toast.error('Failed to connect to server')
      }

      if (accountsRes.status === 'fulfilled') {
        if (accountsRes.value.ok) {
          const accountsData = await accountsRes.value.json()
          setAccounts(accountsData.filter((acc: Account) => acc.is_active))
        } else {
          console.error('Failed to load chart of accounts:', accountsRes.value.status)
        }
      }
    } catch (error) {
      console.error('Error fetching data:', error)
      const errorMessage = error instanceof Error ? error.message : 'Unknown error'
      toast.error(`Error connecting to server: ${errorMessage}`)
    } finally {
      setLoading(false)
    }
  }

  const calculateTotals = () => {
    const totalDebit = formData.lines
      .filter(line => line.debit_account_id)
      .reduce((sum, line) => sum + (Number(line.amount) || 0), 0)
    
    const totalCredit = formData.lines
      .filter(line => line.credit_account_id)
      .reduce((sum, line) => sum + (Number(line.amount) || 0), 0)
    
    return { totalDebit, totalCredit }
  }

  const isBalanced = () => {
    const { totalDebit, totalCredit } = calculateTotals()
    return Math.abs(totalDebit - totalCredit) < 0.01 && totalDebit > 0
  }

  const addLine = () => {
    setFormData({
      ...formData,
      lines: [
        ...formData.lines,
        {
          line_number: formData.lines.length + 1,
          description: '',
          debit_account_id: null,
          credit_account_id: null,
          amount: 0
        }
      ]
    })
  }

  const removeLine = (index: number) => {
    if (formData.lines.length <= 2) {
      toast.error('Journal entry must have at least 2 lines')
      return
    }
    const newLines = formData.lines.filter((_, i) => i !== index).map((line, i) => ({
      ...line,
      line_number: i + 1
    }))
    setFormData({ ...formData, lines: newLines })
  }

  const updateLine = (index: number, field: string, value: any) => {
    const newLines = [...formData.lines]
    if (field === 'debit_account_id') {
      newLines[index] = { ...newLines[index], debit_account_id: value ? parseInt(value) : null, credit_account_id: null }
    } else if (field === 'credit_account_id') {
      newLines[index] = { ...newLines[index], credit_account_id: value ? parseInt(value) : null, debit_account_id: null }
    } else {
      newLines[index] = { ...newLines[index], [field]: value }
    }
    setFormData({ ...formData, lines: newLines })
  }

  const handleCreate = async (e: React.FormEvent) => {
    e.preventDefault()

    if (!isBalanced()) {
      toast.error('Journal entry must be balanced (Total Debit = Total Credit)')
      return
    }

    const linesToSubmit = formData.lines.filter(line => 
      (line.debit_account_id || line.credit_account_id) && Number(line.amount) > 0
    )

    if (linesToSubmit.length < 2) {
      toast.error('Journal entry must have at least 2 lines')
      return
    }

    try {
      const token = localStorage.getItem('access_token')
      const baseUrl = process.env.NEXT_PUBLIC_API_BASE_URL || 'http://localhost:8000/api'
      const response = await fetch(`${baseUrl}/journal-entries/`, {
        method: 'POST',
        headers: {
          Authorization: `Bearer ${token}`,
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({
          entry_date: formData.entry_date,
          reference: formData.reference || null,
          description: formData.description || null,
          lines: linesToSubmit.map(line => ({
            line_number: line.line_number,
            description: line.description || null,
            debit_account_id: line.debit_account_id || null,
            credit_account_id: line.credit_account_id || null,
            amount: Number(line.amount)
          }))
        })
      })

      if (response.ok) {
        toast.success('Journal entry created successfully!')
        setShowModal(false)
        resetForm()
        fetchData()
      } else {
        const error = await response.json().catch(() => ({ detail: 'Failed to create journal entry' }))
        console.error('Failed to create journal entry:', error)
        toast.error(error.detail || 'Failed to create journal entry')
      }
    } catch (error) {
      console.error('Error creating journal entry:', error)
      toast.error('Error connecting to server')
    }
  }

  const handleEdit = (entry: JournalEntry) => {
    if (entry.is_posted) {
      toast.error('Cannot edit posted journal entry')
      return
    }
    setEditingEntry(entry)
    setFormData({
      entry_date: entry.entry_date.split('T')[0],
      reference: entry.reference || '',
      description: entry.description || '',
      lines: entry.lines.map(line => ({
        line_number: line.line_number,
        description: line.description || '',
        debit_account_id: line.debit_account_id || null,
        credit_account_id: line.credit_account_id || null,
        amount: Number(line.amount)
      }))
    })
    setShowModal(true)
  }

  const handleUpdate = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!editingEntry) return

    if (!isBalanced()) {
      toast.error('Journal entry must be balanced (Total Debit = Total Credit)')
      return
    }

    const linesToSubmit = formData.lines.filter(line => 
      (line.debit_account_id || line.credit_account_id) && Number(line.amount) > 0
    )

    if (linesToSubmit.length < 2) {
      toast.error('Journal entry must have at least 2 lines')
      return
    }

    try {
      const token = localStorage.getItem('access_token')
      const baseUrl = process.env.NEXT_PUBLIC_API_BASE_URL || 'http://localhost:8000/api'
      const response = await fetch(`${baseUrl}/journal-entries/${editingEntry.id}`, {
        method: 'PUT',
        headers: {
          Authorization: `Bearer ${token}`,
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({
          entry_date: formData.entry_date,
          reference: formData.reference || null,
          description: formData.description || null,
          lines: linesToSubmit.map(line => ({
            line_number: line.line_number,
            description: line.description || null,
            debit_account_id: line.debit_account_id || null,
            credit_account_id: line.credit_account_id || null,
            amount: Number(line.amount)
          }))
        })
      })

      if (response.ok) {
        toast.success('Journal entry updated successfully!')
        setShowModal(false)
        setEditingEntry(null)
        resetForm()
        fetchData()
      } else {
        const error = await response.json().catch(() => ({ detail: 'Failed to update journal entry' }))
        console.error('Failed to update journal entry:', error)
        toast.error(error.detail || 'Failed to update journal entry')
      }
    } catch (error) {
      console.error('Error updating journal entry:', error)
      toast.error('Error connecting to server')
    }
  }

  const handlePost = async (entryId: number) => {
    try {
      const token = localStorage.getItem('access_token')
      const baseUrl = process.env.NEXT_PUBLIC_API_BASE_URL || 'http://localhost:8000/api'
      const response = await fetch(`${baseUrl}/journal-entries/${entryId}/post`, {
        method: 'POST',
        headers: {
          Authorization: `Bearer ${token}`
        }
      })

      if (response.ok) {
        toast.success('Journal entry posted successfully!')
        fetchData()
      } else {
        const error = await response.json().catch(() => ({ detail: 'Failed to post journal entry' }))
        toast.error(error.detail || 'Failed to post journal entry')
      }
    } catch (error) {
      console.error('Error posting journal entry:', error)
      toast.error('Error connecting to server')
    }
  }

  const handleUnpost = async (entryId: number) => {
    try {
      const token = localStorage.getItem('access_token')
      const baseUrl = process.env.NEXT_PUBLIC_API_BASE_URL || 'http://localhost:8000/api'
      const response = await fetch(`${baseUrl}/journal-entries/${entryId}/unpost`, {
        method: 'POST',
        headers: {
          Authorization: `Bearer ${token}`
        }
      })

      if (response.ok) {
        toast.success('Journal entry unposted successfully!')
        fetchData()
      } else {
        const error = await response.json().catch(() => ({ detail: 'Failed to unpost journal entry' }))
        toast.error(error.detail || 'Failed to unpost journal entry')
      }
    } catch (error) {
      console.error('Error unposting journal entry:', error)
      toast.error('Error connecting to server')
    }
  }

  const handleDelete = async (entryId: number) => {
    try {
      const token = localStorage.getItem('access_token')
      const baseUrl = process.env.NEXT_PUBLIC_API_BASE_URL || 'http://localhost:8000/api'
      const response = await fetch(`${baseUrl}/journal-entries/${entryId}`, {
        method: 'DELETE',
        headers: {
          Authorization: `Bearer ${token}`
        }
      })

      if (response.ok || response.status === 204) {
        toast.success('Journal entry deleted successfully!')
        setShowDeleteConfirm(null)
        fetchData()
      } else {
        const error = await response.json().catch(() => ({ detail: 'Failed to delete journal entry' }))
        console.error('Failed to delete journal entry:', error)
        toast.error(error.detail || 'Failed to delete journal entry')
      }
    } catch (error) {
      console.error('Error deleting journal entry:', error)
      toast.error('Error connecting to server')
    }
  }

  const handleView = async (entryId: number) => {
    try {
      const token = localStorage.getItem('access_token')
      const baseUrl = process.env.NEXT_PUBLIC_API_BASE_URL || 'http://localhost:8000/api'
      const response = await fetch(`${baseUrl}/journal-entries/${entryId}`, {
        headers: { Authorization: `Bearer ${token}` }
      })

      if (response.ok) {
        const entry = await response.json()
        setViewingEntry(entry)
        setShowViewModal(true)
      } else {
        toast.error('Failed to load journal entry')
      }
    } catch (error) {
      console.error('Error loading journal entry:', error)
      toast.error('Error connecting to server')
    }
  }

  const resetForm = () => {
    setFormData({
      entry_date: new Date().toISOString().split('T')[0],
      reference: '',
      description: '',
      lines: [
        { line_number: 1, description: '', debit_account_id: null, credit_account_id: null, amount: 0 },
        { line_number: 2, description: '', debit_account_id: null, credit_account_id: null, amount: 0 }
      ]
    })
    setEditingEntry(null)
  }

  const handleCloseModal = () => {
    setShowModal(false)
    resetForm()
  }

  const { totalDebit, totalCredit } = calculateTotals()
  const balanceDifference = Math.abs(totalDebit - totalCredit)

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
              <h1 className="text-3xl font-bold text-gray-900">Journal Entries</h1>
              <p className="text-gray-600 mt-1">Manual accounting entries</p>
            </div>
            <button
              onClick={() => {
                resetForm()
                setShowModal(true)
              }}
              className="flex items-center space-x-2 px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors"
            >
              <Plus className="h-5 w-5" />
              <span>New Journal Entry</span>
            </button>
          </div>

          <div className="bg-white rounded-lg shadow overflow-hidden">
            <table className="min-w-full divide-y divide-gray-200">
              <thead className="bg-gray-50">
                <tr>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Entry #</th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Date</th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Reference</th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Description</th>
                  <th className="px-6 py-3 text-right text-xs font-medium text-gray-500 uppercase">Debit</th>
                  <th className="px-6 py-3 text-right text-xs font-medium text-gray-500 uppercase">Credit</th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Status</th>
                  <th className="px-6 py-3 text-right text-xs font-medium text-gray-500 uppercase">Actions</th>
                </tr>
              </thead>
              <tbody className="bg-white divide-y divide-gray-200">
                {entries.map((entry) => (
                  <tr key={entry.id} className="hover:bg-gray-50">
                    <td className="px-6 py-4 whitespace-nowrap text-sm font-medium text-gray-900">
                      {entry.entry_number}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-600">
                      {new Date(entry.entry_date).toLocaleDateString()}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-600">
                      {entry.reference || '-'}
                    </td>
                    <td className="px-6 py-4 text-sm text-gray-900">
                      {entry.description || '-'}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm text-right font-medium text-gray-900">
                      ৳{Number(entry.total_debit || 0).toFixed(2)}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm text-right font-medium text-gray-900">
                      ৳{Number(entry.total_credit || 0).toFixed(2)}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap">
                      <span className={`px-2 py-1 text-xs rounded-full ${
                        entry.is_posted 
                          ? 'bg-green-100 text-green-800' 
                          : 'bg-yellow-100 text-yellow-800'
                      }`}>
                        {entry.is_posted ? 'Posted' : 'Draft'}
                      </span>
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-right text-sm font-medium">
                      <div className="flex items-center justify-end space-x-2">
                        <button
                          onClick={() => handleView(entry.id)}
                          className="text-blue-600 hover:text-blue-900"
                          title="View"
                        >
                          <Eye className="h-4 w-4" />
                        </button>
                        {!entry.is_posted && (
                          <>
                            <button
                              onClick={() => handleEdit(entry)}
                              className="text-blue-600 hover:text-blue-900"
                              title="Edit"
                            >
                              <Edit2 className="h-4 w-4" />
                            </button>
                            <button
                              onClick={() => setShowDeleteConfirm(entry.id)}
                              className="text-red-600 hover:text-red-900"
                              title="Delete"
                            >
                              <Trash2 className="h-4 w-4" />
                            </button>
                          </>
                        )}
                        {entry.is_posted ? (
                          <button
                            onClick={() => handleUnpost(entry.id)}
                            className="text-orange-600 hover:text-orange-900"
                            title="Unpost"
                          >
                            <XCircle className="h-4 w-4" />
                          </button>
                        ) : (
                          <button
                            onClick={() => handlePost(entry.id)}
                            className="text-green-600 hover:text-green-900"
                            title="Post"
                          >
                            <CheckCircle className="h-4 w-4" />
                          </button>
                        )}
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
            {entries.length === 0 && (
              <div className="text-center py-12 text-gray-500">
                No journal entries found. Create your first entry to get started.
              </div>
            )}
          </div>
        </div>
      </div>

      {/* Delete Confirmation Modal */}
      {showDeleteConfirm && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
          <div className="bg-white rounded-lg p-6 max-w-md w-full">
            <h2 className="text-xl font-bold mb-4">Delete Journal Entry</h2>
            <p className="text-gray-600 mb-6">
              Are you sure you want to delete this journal entry? This action cannot be undone.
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

      {/* View Modal */}
      {showViewModal && viewingEntry && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 overflow-y-auto">
          <div className="bg-white rounded-lg p-8 max-w-4xl w-full max-h-[90vh] overflow-y-auto my-8">
            <div className="flex justify-between items-center mb-6">
              <h2 className="text-2xl font-bold">Journal Entry: {viewingEntry.entry_number}</h2>
              <button
                onClick={() => {
                  setShowViewModal(false)
                  setViewingEntry(null)
                }}
                className="text-gray-400 hover:text-gray-600"
              >
                <X className="h-6 w-6" />
              </button>
            </div>

            <div className="grid grid-cols-2 gap-4 mb-6">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">Date</label>
                <p className="text-gray-900">{new Date(viewingEntry.entry_date).toLocaleDateString()}</p>
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">Reference</label>
                <p className="text-gray-900">{viewingEntry.reference || '-'}</p>
              </div>
              <div className="col-span-2">
                <label className="block text-sm font-medium text-gray-700 mb-1">Description</label>
                <p className="text-gray-900">{viewingEntry.description || '-'}</p>
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">Status</label>
                <span className={`px-2 py-1 text-xs rounded-full ${
                  viewingEntry.is_posted 
                    ? 'bg-green-100 text-green-800' 
                    : 'bg-yellow-100 text-yellow-800'
                }`}>
                  {viewingEntry.is_posted ? 'Posted' : 'Draft'}
                </span>
              </div>
            </div>

            <div className="border-t pt-4">
              <h3 className="text-lg font-semibold mb-4">Entry Lines</h3>
              <table className="min-w-full divide-y divide-gray-200">
                <thead className="bg-gray-50">
                  <tr>
                    <th className="px-4 py-2 text-left text-xs font-medium text-gray-500 uppercase">Line</th>
                    <th className="px-4 py-2 text-left text-xs font-medium text-gray-500 uppercase">Account</th>
                    <th className="px-4 py-2 text-left text-xs font-medium text-gray-500 uppercase">Description</th>
                    <th className="px-4 py-2 text-right text-xs font-medium text-gray-500 uppercase">Debit</th>
                    <th className="px-4 py-2 text-right text-xs font-medium text-gray-500 uppercase">Credit</th>
                  </tr>
                </thead>
                <tbody className="bg-white divide-y divide-gray-200">
                  {viewingEntry.lines.map((line) => (
                    <tr key={line.id}>
                      <td className="px-4 py-2 text-sm text-gray-900">{line.line_number}</td>
                      <td className="px-4 py-2 text-sm text-gray-900">
                        {line.debit_account_id 
                          ? `${line.debit_account_code} - ${line.debit_account_name}`
                          : line.credit_account_id
                          ? `${line.credit_account_code} - ${line.credit_account_name}`
                          : '-'
                        }
                      </td>
                      <td className="px-4 py-2 text-sm text-gray-600">{line.description || '-'}</td>
                      <td className="px-4 py-2 text-sm text-right font-medium text-gray-900">
                        {line.debit_account_id ? `৳${Number(line.amount).toFixed(2)}` : '-'}
                      </td>
                      <td className="px-4 py-2 text-sm text-right font-medium text-gray-900">
                        {line.credit_account_id ? `৳${Number(line.amount).toFixed(2)}` : '-'}
                      </td>
                    </tr>
                  ))}
                </tbody>
                <tfoot className="bg-gray-50">
                  <tr>
                    <td colSpan={3} className="px-4 py-2 text-sm font-semibold text-gray-900 text-right">Total:</td>
                    <td className="px-4 py-2 text-sm font-semibold text-gray-900 text-right">
                      ৳{Number(viewingEntry.total_debit).toFixed(2)}
                    </td>
                    <td className="px-4 py-2 text-sm font-semibold text-gray-900 text-right">
                      ৳{Number(viewingEntry.total_credit).toFixed(2)}
                    </td>
                  </tr>
                </tfoot>
              </table>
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
                {editingEntry ? 'Edit Journal Entry' : 'New Journal Entry'}
              </h2>
              <button
                onClick={handleCloseModal}
                className="text-gray-400 hover:text-gray-600"
              >
                <X className="h-6 w-6" />
              </button>
            </div>

            <form onSubmit={editingEntry ? handleUpdate : handleCreate}>
              <div className="grid grid-cols-2 gap-4 mb-6">
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    Entry Date *
                  </label>
                  <input
                    type="date"
                    required
                    value={formData.entry_date}
                    onChange={(e) => setFormData({ ...formData, entry_date: e.target.value })}
                    className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500"
                  />
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    Reference
                  </label>
                  <input
                    type="text"
                    value={formData.reference}
                    onChange={(e) => setFormData({ ...formData, reference: e.target.value })}
                    className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500"
                    placeholder="Optional reference"
                  />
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
              </div>

              <div className="mb-6">
                <div className="flex items-center justify-between mb-4">
                  <h3 className="text-lg font-semibold">Entry Lines</h3>
                  <button
                    type="button"
                    onClick={addLine}
                    className="px-3 py-1 text-sm bg-blue-600 text-white rounded hover:bg-blue-700"
                  >
                    Add Line
                  </button>
                </div>

                <div className="overflow-x-auto">
                  <table className="min-w-full divide-y divide-gray-200">
                    <thead className="bg-gray-50">
                      <tr>
                        <th className="px-3 py-2 text-left text-xs font-medium text-gray-500 uppercase">Line</th>
                        <th className="px-3 py-2 text-left text-xs font-medium text-gray-500 uppercase">Account</th>
                        <th className="px-3 py-2 text-left text-xs font-medium text-gray-500 uppercase">Type</th>
                        <th className="px-3 py-2 text-left text-xs font-medium text-gray-500 uppercase">Description</th>
                        <th className="px-3 py-2 text-right text-xs font-medium text-gray-500 uppercase">Amount</th>
                        <th className="px-3 py-2 text-center text-xs font-medium text-gray-500 uppercase">Action</th>
                      </tr>
                    </thead>
                    <tbody className="bg-white divide-y divide-gray-200">
                      {formData.lines.map((line, index) => (
                        <tr key={index}>
                          <td className="px-3 py-2 text-sm text-gray-900">{line.line_number}</td>
                          <td className="px-3 py-2">
                            <select
                              value={line.debit_account_id || line.credit_account_id || ''}
                              onChange={(e) => {
                                const value = e.target.value ? parseInt(e.target.value) : null
                                if (value) {
                                  // Determine if it's debit or credit based on which field is empty
                                  if (!line.debit_account_id && !line.credit_account_id) {
                                    // First time selecting - default to debit
                                    updateLine(index, 'debit_account_id', value)
                                  } else if (line.debit_account_id) {
                                    updateLine(index, 'debit_account_id', value)
                                  } else {
                                    updateLine(index, 'credit_account_id', value)
                                  }
                                } else {
                                  updateLine(index, 'debit_account_id', null)
                                  updateLine(index, 'credit_account_id', null)
                                }
                              }}
                              className="w-full px-2 py-1 text-sm border border-gray-300 rounded focus:ring-2 focus:ring-blue-500"
                              required
                            >
                              <option value="">Select Account</option>
                              {accounts.map((account) => (
                                <option key={account.id} value={account.id}>
                                  {account.account_code} - {account.account_name}
                                </option>
                              ))}
                            </select>
                          </td>
                          <td className="px-3 py-2">
                            <select
                              value={line.debit_account_id ? 'debit' : line.credit_account_id ? 'credit' : ''}
                              onChange={(e) => {
                                const accountId = line.debit_account_id || line.credit_account_id
                                if (accountId) {
                                  if (e.target.value === 'debit') {
                                    updateLine(index, 'debit_account_id', accountId)
                                  } else {
                                    updateLine(index, 'credit_account_id', accountId)
                                  }
                                }
                              }}
                              className="w-full px-2 py-1 text-sm border border-gray-300 rounded focus:ring-2 focus:ring-blue-500"
                              required
                            >
                              <option value="">Select Type</option>
                              <option value="debit">Debit</option>
                              <option value="credit">Credit</option>
                            </select>
                          </td>
                          <td className="px-3 py-2">
                            <input
                              type="text"
                              value={line.description}
                              onChange={(e) => updateLine(index, 'description', e.target.value)}
                              className="w-full px-2 py-1 text-sm border border-gray-300 rounded focus:ring-2 focus:ring-blue-500"
                              placeholder="Optional"
                            />
                          </td>
                          <td className="px-3 py-2">
                            <input
                              type="number"
                              step="0.01"
                              min="0"
                              value={line.amount}
                              onChange={(e) => updateLine(index, 'amount', e.target.value)}
                              className="w-full px-2 py-1 text-sm border border-gray-300 rounded text-right focus:ring-2 focus:ring-blue-500"
                              placeholder="0.00"
                              required
                            />
                          </td>
                          <td className="px-3 py-2 text-center">
                            {formData.lines.length > 2 && (
                              <button
                                type="button"
                                onClick={() => removeLine(index)}
                                className="text-red-600 hover:text-red-900"
                              >
                                <Trash2 className="h-4 w-4" />
                              </button>
                            )}
                          </td>
                        </tr>
                      ))}
                    </tbody>
                    <tfoot className="bg-gray-50">
                      <tr>
                        <td colSpan={4} className="px-3 py-2 text-sm font-semibold text-gray-900 text-right">
                          Total:
                        </td>
                        <td colSpan={2} className="px-3 py-2">
                          <div className="flex justify-between text-sm">
                            <span className="font-semibold">Debit: ৳{totalDebit.toFixed(2)}</span>
                            <span className="font-semibold">Credit: ৳{totalCredit.toFixed(2)}</span>
                          </div>
                          {balanceDifference > 0.01 && (
                            <div className="mt-1 text-xs text-red-600 flex items-center">
                              <AlertCircle className="h-3 w-3 mr-1" />
                              Difference: ৳{balanceDifference.toFixed(2)}
                            </div>
                          )}
                          {isBalanced() && (
                            <div className="mt-1 text-xs text-green-600 flex items-center">
                              <CheckCircle className="h-3 w-3 mr-1" />
                              Balanced
                            </div>
                          )}
                        </td>
                      </tr>
                    </tfoot>
                  </table>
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
                  disabled={!isBalanced()}
                  className={`px-4 py-2 rounded-lg ${
                    isBalanced()
                      ? 'bg-blue-600 text-white hover:bg-blue-700'
                      : 'bg-gray-300 text-gray-500 cursor-not-allowed'
                  }`}
                >
                  {editingEntry ? 'Update Entry' : 'Create Entry'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  )
}
