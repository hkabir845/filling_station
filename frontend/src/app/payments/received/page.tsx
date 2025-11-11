'use client'

import { useEffect, useState } from 'react'
import { useRouter } from 'next/navigation'
import Sidebar from '@/components/Sidebar'
import { Plus, Check, X, DollarSign, AlertCircle } from 'lucide-react'

interface OutstandingInvoice {
  id: number
  invoice_number: string
  invoice_date: string
  due_date: string | null
  customer_id: number
  customer_name: string
  total_amount: number
  amount_paid: number
  balance_due: number
  days_overdue: number | null
}

interface Customer {
  id: number
  customer_number: string
  display_name: string
}

interface PaymentAllocation {
  invoice_id: number
  allocated_amount: number
  discount_amount: number
}

export default function PaymentReceivedPage() {
  const router = useRouter()
  const [loading, setLoading] = useState(true)
  const [customers, setCustomers] = useState<Customer[]>([])
  const [selectedCustomerId, setSelectedCustomerId] = useState<number | null>(null)
  const [outstandingInvoices, setOutstandingInvoices] = useState<OutstandingInvoice[]>([])
  const [paymentDate, setPaymentDate] = useState(new Date().toISOString().split('T')[0])
  const [paymentMethod, setPaymentMethod] = useState('cash')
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
    fetchCustomers()
  }, [router])

  useEffect(() => {
    if (selectedCustomerId) {
      fetchOutstandingInvoices(selectedCustomerId)
    } else {
      setOutstandingInvoices([])
    }
  }, [selectedCustomerId])

  const fetchCustomers = async () => {
    try {
      const token = localStorage.getItem('access_token')
      const response = await fetch('http://localhost:8000/api/customers/', {
        headers: { Authorization: `Bearer ${token}` }
      })
      if (response.ok) {
        const data = await response.json()
        setCustomers(data)
      }
    } catch (error) {
      console.error('Error fetching customers:', error)
    } finally {
      setLoading(false)
    }
  }

  const fetchOutstandingInvoices = async (customerId: number) => {
    try {
      const token = localStorage.getItem('access_token')
      const response = await fetch(`http://localhost:8000/api/payments/received/outstanding?customer_id=${customerId}`, {
        headers: { Authorization: `Bearer ${token}` }
      })
      if (response.ok) {
        const data = await response.json()
        setOutstandingInvoices(data)
        // Initialize allocations with all invoices (auto-allocate)
        setAllocations(data.map((inv: OutstandingInvoice) => ({
          invoice_id: inv.id,
          allocated_amount: 0,
          discount_amount: 0
        })))
      }
    } catch (error) {
      console.error('Error fetching outstanding invoices:', error)
    }
  }

  const handleAllocationChange = (invoiceId: number, amount: number) => {
    const invoice = outstandingInvoices.find(inv => inv.id === invoiceId)
    if (!invoice) return

    // Don't allow allocation more than balance due
    const maxAmount = invoice.balance_due
    const allocatedAmount = Math.min(Math.max(0, amount), maxAmount)

    setAllocations(prev => {
      const updated = prev.map(alloc =>
        alloc.invoice_id === invoiceId
          ? { ...alloc, allocated_amount: allocatedAmount }
          : alloc
      )
      return updated
    })

    // Update total payment amount
    const newTotal = allocations
      .filter(a => a.invoice_id !== invoiceId)
      .reduce((sum, a) => sum + a.allocated_amount, 0) + allocatedAmount
    setTotalPaymentAmount(newTotal)
  }

  const handleAutoAllocate = () => {
    // Auto-allocate payment amount to invoices (FIFO - oldest first)
    let remaining = totalPaymentAmount
    const newAllocations = outstandingInvoices.map(invoice => {
      const allocation = allocations.find(a => a.invoice_id === invoice.id)
      if (remaining <= 0) {
        return { ...allocation!, allocated_amount: 0 }
      }
      const amount = Math.min(remaining, invoice.balance_due)
      remaining -= amount
      return { ...allocation!, allocated_amount: amount }
    })
    setAllocations(newAllocations)
  }

  const handlePaymentAmountChange = (amount: number) => {
    setTotalPaymentAmount(amount)
    // Auto-allocate if amount is entered
    if (amount > 0) {
      let remaining = amount
      const newAllocations = outstandingInvoices.map(invoice => {
        if (remaining <= 0) {
          return { invoice_id: invoice.id, allocated_amount: 0, discount_amount: 0 }
        }
        const allocatedAmount = Math.min(remaining, invoice.balance_due)
        remaining -= allocatedAmount
        return { invoice_id: invoice.id, allocated_amount: allocatedAmount, discount_amount: 0 }
      })
      setAllocations(newAllocations)
    }
  }

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    setError('')
    setSubmitting(true)

    if (!selectedCustomerId) {
      setError('Please select a customer')
      setSubmitting(false)
      return
    }

    if (totalPaymentAmount <= 0) {
      setError('Payment amount must be greater than 0')
      setSubmitting(false)
      return
    }

    const validAllocations = allocations.filter(a => a.allocated_amount > 0)
    if (validAllocations.length === 0) {
      setError('Please allocate payment to at least one invoice')
      setSubmitting(false)
      return
    }

    // Validate total allocation matches payment amount
    const totalAllocated = validAllocations.reduce((sum, a) => sum + a.allocated_amount, 0)
    if (Math.abs(totalAllocated - totalPaymentAmount) > 0.01) {
      setError(`Total allocation (${totalAllocated.toFixed(2)}) must equal payment amount (${totalPaymentAmount.toFixed(2)})`)
      setSubmitting(false)
      return
    }

    try {
      const token = localStorage.getItem('access_token')
      const response = await fetch('http://localhost:8000/api/payments/received', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          Authorization: `Bearer ${token}`
        },
        body: JSON.stringify({
          customer_id: selectedCustomerId,
          payment_date: paymentDate,
          payment_method: paymentMethod,
          amount: totalPaymentAmount,
          reference_number: referenceNumber || null,
          memo: memo || null,
          allocations: validAllocations
        })
      })

      if (response.ok) {
        // Reset form
        setShowForm(false)
        setSelectedCustomerId(null)
        setPaymentDate(new Date().toISOString().split('T')[0])
        setPaymentMethod('cash')
        setReferenceNumber('')
        setMemo('')
        setTotalPaymentAmount(0)
        setAllocations([])
        // Refresh invoices
        if (selectedCustomerId) {
          fetchOutstandingInvoices(selectedCustomerId)
        }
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
              <h1 className="text-3xl font-bold text-gray-900">Payment Received</h1>
              <p className="text-gray-600 mt-1">Record customer payments and allocate to invoices</p>
            </div>
            <button
              onClick={() => setShowForm(!showForm)}
              className="flex items-center space-x-2 px-4 py-2 bg-green-600 text-white rounded-lg hover:bg-green-700"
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
                      Customer *
                    </label>
                    <select
                      value={selectedCustomerId || ''}
                      onChange={(e) => setSelectedCustomerId(Number(e.target.value) || null)}
                      className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                      required
                    >
                      <option value="">Select Customer</option>
                      {customers.map(customer => (
                        <option key={customer.id} value={customer.id}>
                          {customer.display_name}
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
                      <option value="cash">Cash</option>
                      <option value="check">Check</option>
                      <option value="credit_card">Credit Card</option>
                      <option value="debit_card">Debit Card</option>
                      <option value="bank_transfer">Bank Transfer</option>
                      <option value="ach">ACH</option>
                      <option value="wire_transfer">Wire Transfer</option>
                      <option value="mobile_payment">Mobile Payment</option>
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

                  <div>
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

                {selectedCustomerId && outstandingInvoices.length > 0 && (
                  <div className="mt-6">
                    <div className="flex items-center justify-between mb-4">
                      <h3 className="text-lg font-semibold">Allocate Payment to Invoices</h3>
                      <button
                        type="button"
                        onClick={handleAutoAllocate}
                        className="text-sm text-blue-600 hover:text-blue-800"
                      >
                        Auto-allocate (FIFO)
                      </button>
                    </div>
                    
                    <div className="border border-gray-200 rounded-lg overflow-hidden">
                      <table className="min-w-full divide-y divide-gray-200">
                        <thead className="bg-gray-50">
                          <tr>
                            <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">Invoice #</th>
                            <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">Date</th>
                            <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">Due Date</th>
                            <th className="px-4 py-3 text-right text-xs font-medium text-gray-500 uppercase">Total</th>
                            <th className="px-4 py-3 text-right text-xs font-medium text-gray-500 uppercase">Paid</th>
                            <th className="px-4 py-3 text-right text-xs font-medium text-gray-500 uppercase">Balance</th>
                            <th className="px-4 py-3 text-right text-xs font-medium text-gray-500 uppercase">Allocate</th>
                          </tr>
                        </thead>
                        <tbody className="bg-white divide-y divide-gray-200">
                          {outstandingInvoices.map((invoice) => {
                            const allocation = allocations.find(a => a.invoice_id === invoice.id)
                            const allocatedAmount = allocation?.allocated_amount || 0
                            
                            return (
                              <tr key={invoice.id} className={allocatedAmount > 0 ? 'bg-green-50' : ''}>
                                <td className="px-4 py-3 text-sm font-medium text-gray-900">
                                  {invoice.invoice_number}
                                  {invoice.days_overdue && invoice.days_overdue > 0 && (
                                    <span className="ml-2 text-xs text-red-600">({invoice.days_overdue}d overdue)</span>
                                  )}
                                </td>
                                <td className="px-4 py-3 text-sm text-gray-600">
                                  {new Date(invoice.invoice_date).toLocaleDateString()}
                                </td>
                                <td className="px-4 py-3 text-sm text-gray-600">
                                  {invoice.due_date ? new Date(invoice.due_date).toLocaleDateString() : '-'}
                                </td>
                                <td className="px-4 py-3 text-sm text-right text-gray-900">
                                  ${invoice.total_amount.toFixed(2)}
                                </td>
                                <td className="px-4 py-3 text-sm text-right text-gray-600">
                                  ${invoice.amount_paid.toFixed(2)}
                                </td>
                                <td className="px-4 py-3 text-sm text-right font-medium text-gray-900">
                                  ${invoice.balance_due.toFixed(2)}
                                </td>
                                <td className="px-4 py-3 text-sm text-right">
                                  <input
                                    type="number"
                                    step="0.01"
                                    min="0"
                                    max={invoice.balance_due}
                                    value={allocatedAmount}
                                    onChange={(e) => handleAllocationChange(invoice.id, Number(e.target.value))}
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
                    className="px-4 py-2 bg-green-600 text-white rounded-md hover:bg-green-700 disabled:opacity-50"
                  >
                    {submitting ? 'Processing...' : 'Record Payment'}
                  </button>
                </div>
              </form>
            </div>
          )}

          {!showForm && selectedCustomerId && outstandingInvoices.length > 0 && (
            <div className="bg-white rounded-lg shadow-md p-6">
              <h2 className="text-xl font-semibold mb-4">Outstanding Invoices</h2>
              <div className="border border-gray-200 rounded-lg overflow-hidden">
                <table className="min-w-full divide-y divide-gray-200">
                  <thead className="bg-gray-50">
                    <tr>
                      <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">Invoice #</th>
                      <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">Date</th>
                      <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">Due Date</th>
                      <th className="px-4 py-3 text-right text-xs font-medium text-gray-500 uppercase">Total</th>
                      <th className="px-4 py-3 text-right text-xs font-medium text-gray-500 uppercase">Paid</th>
                      <th className="px-4 py-3 text-right text-xs font-medium text-gray-500 uppercase">Balance</th>
                    </tr>
                  </thead>
                  <tbody className="bg-white divide-y divide-gray-200">
                    {outstandingInvoices.map((invoice) => (
                      <tr key={invoice.id}>
                        <td className="px-4 py-3 text-sm font-medium text-gray-900">
                          {invoice.invoice_number}
                          {invoice.days_overdue && invoice.days_overdue > 0 && (
                            <span className="ml-2 text-xs text-red-600">({invoice.days_overdue}d overdue)</span>
                          )}
                        </td>
                        <td className="px-4 py-3 text-sm text-gray-600">
                          {new Date(invoice.invoice_date).toLocaleDateString()}
                        </td>
                        <td className="px-4 py-3 text-sm text-gray-600">
                          {invoice.due_date ? new Date(invoice.due_date).toLocaleDateString() : '-'}
                        </td>
                        <td className="px-4 py-3 text-sm text-right text-gray-900">
                          ${invoice.total_amount.toFixed(2)}
                        </td>
                        <td className="px-4 py-3 text-sm text-right text-gray-600">
                          ${invoice.amount_paid.toFixed(2)}
                        </td>
                        <td className="px-4 py-3 text-sm text-right font-medium text-gray-900">
                          ${invoice.balance_due.toFixed(2)}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  )
}

