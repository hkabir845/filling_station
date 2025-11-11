'use client'

import { useEffect, useState } from 'react'
import { useRouter } from 'next/navigation'
import Sidebar from '@/components/Sidebar'
import { Plus, AlertCircle } from 'lucide-react'

interface OutstandingBill {
  id: number
  bill_number: string
  bill_date: string
  due_date: string | null
  vendor_id: number
  vendor_name: string
  total_amount: number
  amount_paid: number
  balance_due: number
  days_overdue: number | null
}

interface Vendor {
  id: number
  vendor_number: string
  vendor_name: string
}

interface BankAccount {
  id: number
  account_number: string
  account_name: string
  current_balance: number
}

interface PaymentAllocation {
  bill_id: number
  allocated_amount: number
  discount_amount: number
}

export default function PaymentMadePage() {
  const router = useRouter()
  const [loading, setLoading] = useState(true)
  const [vendors, setVendors] = useState<Vendor[]>([])
  const [bankAccounts, setBankAccounts] = useState<BankAccount[]>([])
  const [selectedVendorId, setSelectedVendorId] = useState<number | null>(null)
  const [selectedBankAccountId, setSelectedBankAccountId] = useState<number | null>(null)
  const [outstandingBills, setOutstandingBills] = useState<OutstandingBill[]>([])
  const [paymentDate, setPaymentDate] = useState(new Date().toISOString().split('T')[0])
  const [paymentMethod, setPaymentMethod] = useState('check')
  const [referenceNumber, setReferenceNumber] = useState('')
  const [memo, setMemo] = useState('')
  const [totalPaymentAmount, setTotalPaymentAmount] = useState(0)
  const [allocations, setAllocations] = useState<PaymentAllocation[]>([])
  const [showForm, setShowForm] = useState(false)
  const [submitting, setSubmitting] = useState(false)
  const [error, setError] = useState('')

  useEffect(() => {
    const token = localStorage.getItem('access_token')
    if (!token) {
      router.push('/login')
      return
    }
    fetchVendors()
    fetchBankAccounts()
  }, [router])

  useEffect(() => {
    if (selectedVendorId) {
      fetchOutstandingBills(selectedVendorId)
    } else {
      setOutstandingBills([])
    }
  }, [selectedVendorId])

  const fetchVendors = async () => {
    try {
      const token = localStorage.getItem('access_token')
      const response = await fetch('http://localhost:8000/api/vendors/', {
        headers: { Authorization: `Bearer ${token}` }
      })
      if (response.ok) {
        const data = await response.json()
        setVendors(data)
      }
    } catch (error) {
      console.error('Error fetching vendors:', error)
    } finally {
      setLoading(false)
    }
  }

  const fetchBankAccounts = async () => {
    try {
      const token = localStorage.getItem('access_token')
      const response = await fetch('http://localhost:8000/api/bank-accounts/', {
        headers: { Authorization: `Bearer ${token}` }
      })
      if (response.ok) {
        const data = await response.json()
        setBankAccounts(data)
      }
    } catch (error) {
      console.error('Error fetching bank accounts:', error)
    }
  }

  const fetchOutstandingBills = async (vendorId: number) => {
    try {
      const token = localStorage.getItem('access_token')
      const response = await fetch(`http://localhost:8000/api/payments/made/outstanding?vendor_id=${vendorId}`, {
        headers: { Authorization: `Bearer ${token}` }
      })
      if (response.ok) {
        const data = await response.json()
        setOutstandingBills(data)
        setAllocations(data.map((bill: OutstandingBill) => ({
          bill_id: bill.id,
          allocated_amount: 0,
          discount_amount: 0
        })))
      }
    } catch (error) {
      console.error('Error fetching outstanding bills:', error)
    }
  }

  const handleAllocationChange = (billId: number, amount: number) => {
    const bill = outstandingBills.find(b => b.id === billId)
    if (!bill) return

    const maxAmount = bill.balance_due
    const allocatedAmount = Math.min(Math.max(0, amount), maxAmount)

    setAllocations(prev => {
      const updated = prev.map(alloc =>
        alloc.bill_id === billId
          ? { ...alloc, allocated_amount: allocatedAmount }
          : alloc
      )
      const newTotal = updated.reduce((sum, a) => sum + a.allocated_amount, 0)
      setTotalPaymentAmount(newTotal)
      return updated
    })
  }

  const handlePaymentAmountChange = (amount: number) => {
    setTotalPaymentAmount(amount)
    if (amount > 0) {
      let remaining = amount
      const newAllocations = outstandingBills.map(bill => {
        if (remaining <= 0) {
          return { bill_id: bill.id, allocated_amount: 0, discount_amount: 0 }
        }
        const allocatedAmount = Math.min(remaining, bill.balance_due)
        remaining -= allocatedAmount
        return { bill_id: bill.id, allocated_amount: allocatedAmount, discount_amount: 0 }
      })
      setAllocations(newAllocations)
    }
  }

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    setError('')
    setSubmitting(true)

    if (!selectedVendorId) {
      setError('Please select a vendor')
      setSubmitting(false)
      return
    }

    if (!selectedBankAccountId) {
      setError('Please select a bank account')
      setSubmitting(false)
      return
    }

    if (totalPaymentAmount <= 0) {
      setError('Payment amount must be greater than 0')
      setSubmitting(false)
      return
    }

    const selectedBankAccount = bankAccounts.find(b => b.id === selectedBankAccountId)
    if (selectedBankAccount && selectedBankAccount.current_balance < totalPaymentAmount) {
      setError(`Insufficient balance. Available: $${selectedBankAccount.current_balance.toFixed(2)}`)
      setSubmitting(false)
      return
    }

    const validAllocations = allocations.filter(a => a.allocated_amount > 0)
    if (validAllocations.length === 0) {
      setError('Please allocate payment to at least one bill')
      setSubmitting(false)
      return
    }

    const totalAllocated = validAllocations.reduce((sum, a) => sum + a.allocated_amount, 0)
    if (Math.abs(totalAllocated - totalPaymentAmount) > 0.01) {
      setError(`Total allocation (${totalAllocated.toFixed(2)}) must equal payment amount (${totalPaymentAmount.toFixed(2)})`)
      setSubmitting(false)
      return
    }

    try {
      const token = localStorage.getItem('access_token')
      const response = await fetch('http://localhost:8000/api/payments/made', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          Authorization: `Bearer ${token}`
        },
        body: JSON.stringify({
          vendor_id: selectedVendorId,
          payment_date: paymentDate,
          payment_method: paymentMethod,
          amount: totalPaymentAmount,
          bank_account_id: selectedBankAccountId,
          reference_number: referenceNumber || null,
          memo: memo || null,
          allocations: validAllocations
        })
      })

      if (response.ok) {
        setShowForm(false)
        setSelectedVendorId(null)
        setSelectedBankAccountId(null)
        setPaymentDate(new Date().toISOString().split('T')[0])
        setPaymentMethod('check')
        setReferenceNumber('')
        setMemo('')
        setTotalPaymentAmount(0)
        setAllocations([])
        if (selectedVendorId) {
          fetchOutstandingBills(selectedVendorId)
        }
        fetchBankAccounts() // Refresh bank accounts to update balance
        alert('Payment recorded successfully!')
      } else {
        const errorData = await response.json()
        setError(errorData.detail || 'Error recording payment')
      }
    } catch (error) {
      console.error('Error recording payment:', error)
      setError('Error recording payment. Please try again.')
    } finally {
      setSubmitting(false)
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
              <h1 className="text-3xl font-bold text-gray-900">Payment Made</h1>
              <p className="text-gray-600 mt-1">Pay vendor bills and update accounts payable</p>
            </div>
            <button
              onClick={() => setShowForm(!showForm)}
              className="flex items-center space-x-2 px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700"
            >
              <Plus className="h-5 w-5" />
              <span>New Payment</span>
            </button>
          </div>

          {showForm && (
            <div className="bg-white rounded-lg shadow-md p-6 mb-6">
              <h2 className="text-xl font-semibold mb-4">Record Payment</h2>
              
              {error && (
                <div className="bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded mb-4 flex items-center">
                  <AlertCircle className="h-5 w-5 mr-2" />
                  {error}
                </div>
              )}

              <form onSubmit={handleSubmit} className="space-y-4">
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-1">
                      Vendor *
                    </label>
                    <select
                      value={selectedVendorId || ''}
                      onChange={(e) => setSelectedVendorId(Number(e.target.value) || null)}
                      className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                      required
                    >
                      <option value="">Select Vendor</option>
                      {vendors.map(vendor => (
                        <option key={vendor.id} value={vendor.id}>
                          {vendor.vendor_name}
                        </option>
                      ))}
                    </select>
                  </div>

                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-1">
                      Bank Account *
                    </label>
                    <select
                      value={selectedBankAccountId || ''}
                      onChange={(e) => setSelectedBankAccountId(Number(e.target.value) || null)}
                      className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                      required
                    >
                      <option value="">Select Bank Account</option>
                      {bankAccounts.map(account => (
                        <option key={account.id} value={account.id}>
                          {account.account_name} (Balance: ${account.current_balance.toFixed(2)})
                        </option>
                      ))}
                    </select>
                  </div>

                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-1">
                      Payment Date *
                    </label>
                    <input
                      type="date"
                      value={paymentDate}
                      onChange={(e) => setPaymentDate(e.target.value)}
                      className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                      required
                    />
                  </div>

                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-1">
                      Payment Method *
                    </label>
                    <select
                      value={paymentMethod}
                      onChange={(e) => setPaymentMethod(e.target.value)}
                      className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                      required
                    >
                      <option value="check">Check</option>
                      <option value="ach">ACH</option>
                      <option value="wire_transfer">Wire Transfer</option>
                      <option value="bank_transfer">Bank Transfer</option>
                      <option value="credit_card">Credit Card</option>
                      <option value="cash">Cash</option>
                      <option value="other">Other</option>
                    </select>
                  </div>

                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-1">
                      Reference Number
                    </label>
                    <input
                      type="text"
                      value={referenceNumber}
                      onChange={(e) => setReferenceNumber(e.target.value)}
                      placeholder="Check #, Transaction ID, etc."
                      className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                    />
                  </div>

                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-1">
                      Payment Amount *
                    </label>
                    <input
                      type="number"
                      step="0.01"
                      min="0"
                      value={totalPaymentAmount || ''}
                      onChange={(e) => handlePaymentAmountChange(Number(e.target.value))}
                      className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                      required
                    />
                  </div>

                  <div className="md:col-span-2">
                    <label className="block text-sm font-medium text-gray-700 mb-1">
                      Memo
                    </label>
                    <input
                      type="text"
                      value={memo}
                      onChange={(e) => setMemo(e.target.value)}
                      className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                    />
                  </div>
                </div>

                {selectedVendorId && outstandingBills.length > 0 && (
                  <div className="mt-6">
                    <h3 className="text-lg font-semibold mb-4">Allocate Payment to Bills</h3>
                    
                    <div className="border border-gray-200 rounded-lg overflow-hidden">
                      <table className="min-w-full divide-y divide-gray-200">
                        <thead className="bg-gray-50">
                          <tr>
                            <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">Bill #</th>
                            <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">Date</th>
                            <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">Due Date</th>
                            <th className="px-4 py-3 text-right text-xs font-medium text-gray-500 uppercase">Total</th>
                            <th className="px-4 py-3 text-right text-xs font-medium text-gray-500 uppercase">Paid</th>
                            <th className="px-4 py-3 text-right text-xs font-medium text-gray-500 uppercase">Balance</th>
                            <th className="px-4 py-3 text-right text-xs font-medium text-gray-500 uppercase">Allocate</th>
                          </tr>
                        </thead>
                        <tbody className="bg-white divide-y divide-gray-200">
                          {outstandingBills.map((bill) => {
                            const allocation = allocations.find(a => a.bill_id === bill.id)
                            const allocatedAmount = allocation?.allocated_amount || 0
                            
                            return (
                              <tr key={bill.id} className={allocatedAmount > 0 ? 'bg-blue-50' : ''}>
                                <td className="px-4 py-3 text-sm font-medium text-gray-900">
                                  {bill.bill_number}
                                  {bill.days_overdue && bill.days_overdue > 0 && (
                                    <span className="ml-2 text-xs text-red-600">({bill.days_overdue}d overdue)</span>
                                  )}
                                </td>
                                <td className="px-4 py-3 text-sm text-gray-600">
                                  {new Date(bill.bill_date).toLocaleDateString()}
                                </td>
                                <td className="px-4 py-3 text-sm text-gray-600">
                                  {bill.due_date ? new Date(bill.due_date).toLocaleDateString() : '-'}
                                </td>
                                <td className="px-4 py-3 text-sm text-right text-gray-900">
                                  ${bill.total_amount.toFixed(2)}
                                </td>
                                <td className="px-4 py-3 text-sm text-right text-gray-600">
                                  ${bill.amount_paid.toFixed(2)}
                                </td>
                                <td className="px-4 py-3 text-sm text-right font-medium text-gray-900">
                                  ${bill.balance_due.toFixed(2)}
                                </td>
                                <td className="px-4 py-3 text-sm text-right">
                                  <input
                                    type="number"
                                    step="0.01"
                                    min="0"
                                    max={bill.balance_due}
                                    value={allocatedAmount}
                                    onChange={(e) => handleAllocationChange(bill.id, Number(e.target.value))}
                                    className="w-24 px-2 py-1 border border-gray-300 rounded text-right focus:outline-none focus:ring-2 focus:ring-blue-500"
                                  />
                                </td>
                              </tr>
                            )
                          })}
                        </tbody>
                        <tfoot className="bg-gray-50">
                          <tr>
                            <td colSpan={6} className="px-4 py-3 text-sm font-medium text-right text-gray-900">
                              Total Allocated:
                            </td>
                            <td className="px-4 py-3 text-sm font-bold text-right text-gray-900">
                              ${allocations.reduce((sum, a) => sum + a.allocated_amount, 0).toFixed(2)}
                            </td>
                          </tr>
                        </tfoot>
                      </table>
                    </div>
                  </div>
                )}

                <div className="flex justify-end space-x-3 pt-4">
                  <button
                    type="button"
                    onClick={() => setShowForm(false)}
                    className="px-4 py-2 border border-gray-300 rounded-md text-gray-700 hover:bg-gray-50"
                  >
                    Cancel
                  </button>
                  <button
                    type="submit"
                    disabled={submitting}
                    className="px-4 py-2 bg-blue-600 text-white rounded-md hover:bg-blue-700 disabled:opacity-50"
                  >
                    {submitting ? 'Processing...' : 'Record Payment'}
                  </button>
                </div>
              </form>
            </div>
          )}
        </div>
      </div>
    </div>
  )
}

