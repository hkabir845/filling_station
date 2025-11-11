'use client'

import { useEffect, useState } from 'react'
import { useRouter } from 'next/navigation'
import Sidebar from '@/components/Sidebar'
import { Plus, AlertCircle, CheckCircle } from 'lucide-react'

interface UndepositedPayment {
  id: number
  payment_number: string
  payment_date: string
  payment_method: string
  amount: number
  reference_number: string | null
  customer_id: number
  customer_name?: string
  memo: string | null
}

interface BankAccount {
  id: number
  account_number: string
  account_name: string
  current_balance: number
}

interface Deposit {
  id: number
  deposit_number: string
  deposit_date: string
  total_amount: number
  bank_account_id: number
  bank_account_name?: string
  is_reconciled: boolean
  payment_count: number
}

export default function DepositsPage() {
  const router = useRouter()
  const [loading, setLoading] = useState(true)
  const [undepositedPayments, setUndepositedPayments] = useState<UndepositedPayment[]>([])
  const [bankAccounts, setBankAccounts] = useState<BankAccount[]>([])
  const [deposits, setDeposits] = useState<Deposit[]>([])
  const [totalUndeposited, setTotalUndeposited] = useState(0)
  const [showDepositForm, setShowDepositForm] = useState(false)
  const [selectedPaymentIds, setSelectedPaymentIds] = useState<number[]>([])
  const [selectedBankAccountId, setSelectedBankAccountId] = useState<number | null>(null)
  const [depositDate, setDepositDate] = useState(new Date().toISOString().split('T')[0])
  const [depositMemo, setDepositMemo] = useState('')
  const [submitting, setSubmitting] = useState(false)
  const [error, setError] = useState('')

  useEffect(() => {
    const token = localStorage.getItem('access_token')
    if (!token) {
      router.push('/login')
      return
    }
    fetchUndepositedFunds()
    fetchBankAccounts()
    fetchDeposits()
  }, [router])

  const fetchUndepositedFunds = async () => {
    try {
      const token = localStorage.getItem('access_token')
      const response = await fetch('http://localhost:8000/api/payments/undeposited-funds', {
        headers: { Authorization: `Bearer ${token}` }
      })
      if (response.ok) {
        const data = await response.json()
        setUndepositedPayments(data.payments || [])
        setTotalUndeposited(data.total_amount || 0)
      }
    } catch (error) {
      console.error('Error fetching undeposited funds:', error)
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

  const fetchDeposits = async () => {
    try {
      const token = localStorage.getItem('access_token')
      const response = await fetch('http://localhost:8000/api/payments/deposits', {
        headers: { Authorization: `Bearer ${token}` }
      })
      if (response.ok) {
        const data = await response.json()
        setDeposits(data)
      }
    } catch (error) {
      console.error('Error fetching deposits:', error)
    }
  }

  const handlePaymentToggle = (paymentId: number) => {
    setSelectedPaymentIds(prev =>
      prev.includes(paymentId)
        ? prev.filter(id => id !== paymentId)
        : [...prev, paymentId]
    )
  }

  const handleSelectAll = () => {
    if (selectedPaymentIds.length === undepositedPayments.length) {
      setSelectedPaymentIds([])
    } else {
      setSelectedPaymentIds(undepositedPayments.map(p => p.id))
    }
  }

  const handleCreateDeposit = async (e: React.FormEvent) => {
    e.preventDefault()
    setError('')
    setSubmitting(true)

    if (selectedPaymentIds.length === 0) {
      setError('Please select at least one payment to deposit')
      setSubmitting(false)
      return
    }

    if (!selectedBankAccountId) {
      setError('Please select a bank account')
      setSubmitting(false)
      return
    }

    try {
      const token = localStorage.getItem('access_token')
      const response = await fetch('http://localhost:8000/api/payments/deposits', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          Authorization: `Bearer ${token}`
        },
        body: JSON.stringify({
          deposit_date: depositDate,
          bank_account_id: selectedBankAccountId,
          payment_ids: selectedPaymentIds,
          memo: depositMemo || null
        })
      })

      if (response.ok) {
        setShowDepositForm(false)
        setSelectedPaymentIds([])
        setSelectedBankAccountId(null)
        setDepositDate(new Date().toISOString().split('T')[0])
        setDepositMemo('')
        fetchUndepositedFunds()
        fetchDeposits()
        fetchBankAccounts() // Refresh to update balances
        alert('Deposit created successfully!')
      } else {
        const errorData = await response.json()
        setError(errorData.detail || 'Error creating deposit')
      }
    } catch (error) {
      console.error('Error creating deposit:', error)
      setError('Error creating deposit. Please try again.')
    } finally {
      setSubmitting(false)
    }
  }

  const selectedTotal = selectedPaymentIds.reduce((sum, id) => {
    const payment = undepositedPayments.find(p => p.id === id)
    return sum + (payment?.amount || 0)
  }, 0)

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
              <h1 className="text-3xl font-bold text-gray-900">Deposits</h1>
              <p className="text-gray-600 mt-1">Deposit customer payments to bank accounts</p>
            </div>
            {undepositedPayments.length > 0 && (
              <button
                onClick={() => setShowDepositForm(!showDepositForm)}
                className="flex items-center space-x-2 px-4 py-2 bg-purple-600 text-white rounded-lg hover:bg-purple-700"
              >
                <Plus className="h-5 w-5" />
                <span>New Deposit</span>
              </button>
            )}
          </div>

          {/* Summary Card */}
          <div className="bg-white rounded-lg shadow-md p-6 mb-6">
            <div className="flex items-center justify-between">
              <div>
                <h2 className="text-lg font-semibold text-gray-900">Undeposited Funds</h2>
                <p className="text-2xl font-bold text-purple-600 mt-2">${totalUndeposited.toFixed(2)}</p>
                <p className="text-sm text-gray-600 mt-1">{undepositedPayments.length} payment(s) pending deposit</p>
              </div>
              <div className="text-right">
                {undepositedPayments.length > 0 ? (
                  <div className="flex items-center text-yellow-600">
                    <AlertCircle className="h-5 w-5 mr-2" />
                    <span className="font-medium">Action Required</span>
                  </div>
                ) : (
                  <div className="flex items-center text-green-600">
                    <CheckCircle className="h-5 w-5 mr-2" />
                    <span className="font-medium">All Deposited</span>
                  </div>
                )}
              </div>
            </div>
          </div>

          {showDepositForm && (
            <div className="bg-white rounded-lg shadow-md p-6 mb-6">
              <h2 className="text-xl font-semibold mb-4">Create Deposit</h2>
              
              {error && (
                <div className="bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded mb-4 flex items-center">
                  <AlertCircle className="h-5 w-5 mr-2" />
                  {error}
                </div>
              )}

              <form onSubmit={handleCreateDeposit} className="space-y-4">
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-1">
                      Bank Account *
                    </label>
                    <select
                      value={selectedBankAccountId || ''}
                      onChange={(e) => setSelectedBankAccountId(Number(e.target.value) || null)}
                      className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-purple-500"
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
                      Deposit Date *
                    </label>
                    <input
                      type="date"
                      value={depositDate}
                      onChange={(e) => setDepositDate(e.target.value)}
                      className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-purple-500"
                      required
                    />
                  </div>

                  <div className="md:col-span-2">
                    <label className="block text-sm font-medium text-gray-700 mb-1">
                      Memo
                    </label>
                    <input
                      type="text"
                      value={depositMemo}
                      onChange={(e) => setDepositMemo(e.target.value)}
                      className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-purple-500"
                    />
                  </div>
                </div>

                <div className="mt-6">
                  <div className="flex items-center justify-between mb-4">
                    <h3 className="text-lg font-semibold">Select Payments to Deposit</h3>
                    <button
                      type="button"
                      onClick={handleSelectAll}
                      className="text-sm text-purple-600 hover:text-purple-800"
                    >
                      {selectedPaymentIds.length === undepositedPayments.length ? 'Deselect All' : 'Select All'}
                    </button>
                  </div>

                  <div className="border border-gray-200 rounded-lg overflow-hidden">
                    <table className="min-w-full divide-y divide-gray-200">
                      <thead className="bg-gray-50">
                        <tr>
                          <th className="px-4 py-3 text-left">
                            <input
                              type="checkbox"
                              checked={selectedPaymentIds.length === undepositedPayments.length && undepositedPayments.length > 0}
                              onChange={handleSelectAll}
                              className="rounded border-gray-300 text-purple-600 focus:ring-purple-500"
                            />
                          </th>
                          <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">Payment #</th>
                          <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">Date</th>
                          <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">Method</th>
                          <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">Reference</th>
                          <th className="px-4 py-3 text-right text-xs font-medium text-gray-500 uppercase">Amount</th>
                        </tr>
                      </thead>
                      <tbody className="bg-white divide-y divide-gray-200">
                        {undepositedPayments.map((payment) => (
                          <tr key={payment.id} className={selectedPaymentIds.includes(payment.id) ? 'bg-purple-50' : ''}>
                            <td className="px-4 py-3">
                              <input
                                type="checkbox"
                                checked={selectedPaymentIds.includes(payment.id)}
                                onChange={() => handlePaymentToggle(payment.id)}
                                className="rounded border-gray-300 text-purple-600 focus:ring-purple-500"
                              />
                            </td>
                            <td className="px-4 py-3 text-sm font-medium text-gray-900">
                              {payment.payment_number}
                            </td>
                            <td className="px-4 py-3 text-sm text-gray-600">
                              {new Date(payment.payment_date).toLocaleDateString()}
                            </td>
                            <td className="px-4 py-3 text-sm text-gray-600">
                              {payment.payment_method.replace('_', ' ')}
                            </td>
                            <td className="px-4 py-3 text-sm text-gray-600">
                              {payment.reference_number || '-'}
                            </td>
                            <td className="px-4 py-3 text-sm text-right font-medium text-gray-900">
                              ${payment.amount.toFixed(2)}
                            </td>
                          </tr>
                        ))}
                      </tbody>
                      <tfoot className="bg-gray-50">
                        <tr>
                          <td colSpan={5} className="px-4 py-3 text-sm font-medium text-right text-gray-900">
                            Selected Total:
                          </td>
                          <td className="px-4 py-3 text-sm font-bold text-right text-purple-600">
                            ${selectedTotal.toFixed(2)}
                          </td>
                        </tr>
                      </tfoot>
                    </table>
                  </div>
                </div>

                <div className="flex justify-end space-x-3 pt-4">
                  <button
                    type="button"
                    onClick={() => setShowDepositForm(false)}
                    className="px-4 py-2 border border-gray-300 rounded-md text-gray-700 hover:bg-gray-50"
                  >
                    Cancel
                  </button>
                  <button
                    type="submit"
                    disabled={submitting || selectedPaymentIds.length === 0}
                    className="px-4 py-2 bg-purple-600 text-white rounded-md hover:bg-purple-700 disabled:opacity-50"
                  >
                    {submitting ? 'Processing...' : 'Create Deposit'}
                  </button>
                </div>
              </form>
            </div>
          )}

          {/* Undeposited Payments List */}
          {undepositedPayments.length > 0 && !showDepositForm && (
            <div className="bg-white rounded-lg shadow-md p-6 mb-6">
              <h2 className="text-xl font-semibold mb-4">Undeposited Payments</h2>
              <div className="border border-gray-200 rounded-lg overflow-hidden">
                <table className="min-w-full divide-y divide-gray-200">
                  <thead className="bg-gray-50">
                    <tr>
                      <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">Payment #</th>
                      <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">Date</th>
                      <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">Method</th>
                      <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">Reference</th>
                      <th className="px-4 py-3 text-right text-xs font-medium text-gray-500 uppercase">Amount</th>
                    </tr>
                  </thead>
                  <tbody className="bg-white divide-y divide-gray-200">
                    {undepositedPayments.map((payment) => (
                      <tr key={payment.id}>
                        <td className="px-4 py-3 text-sm font-medium text-gray-900">
                          {payment.payment_number}
                        </td>
                        <td className="px-4 py-3 text-sm text-gray-600">
                          {new Date(payment.payment_date).toLocaleDateString()}
                        </td>
                        <td className="px-4 py-3 text-sm text-gray-600">
                          {payment.payment_method.replace('_', ' ')}
                        </td>
                        <td className="px-4 py-3 text-sm text-gray-600">
                          {payment.reference_number || '-'}
                        </td>
                        <td className="px-4 py-3 text-sm text-right font-medium text-gray-900">
                          ${payment.amount.toFixed(2)}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          )}

          {/* Recent Deposits */}
          <div className="bg-white rounded-lg shadow-md p-6">
            <h2 className="text-xl font-semibold mb-4">Recent Deposits</h2>
            {deposits.length > 0 ? (
              <div className="border border-gray-200 rounded-lg overflow-hidden">
                <table className="min-w-full divide-y divide-gray-200">
                  <thead className="bg-gray-50">
                    <tr>
                      <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">Deposit #</th>
                      <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">Date</th>
                      <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">Bank Account</th>
                      <th className="px-4 py-3 text-right text-xs font-medium text-gray-500 uppercase">Amount</th>
                      <th className="px-4 py-3 text-right text-xs font-medium text-gray-500 uppercase">Payments</th>
                      <th className="px-4 py-3 text-center text-xs font-medium text-gray-500 uppercase">Status</th>
                    </tr>
                  </thead>
                  <tbody className="bg-white divide-y divide-gray-200">
                    {deposits.map((deposit) => (
                      <tr key={deposit.id}>
                        <td className="px-4 py-3 text-sm font-medium text-gray-900">
                          {deposit.deposit_number}
                        </td>
                        <td className="px-4 py-3 text-sm text-gray-600">
                          {new Date(deposit.deposit_date).toLocaleDateString()}
                        </td>
                        <td className="px-4 py-3 text-sm text-gray-600">
                          {deposit.bank_account_name || `Account #${deposit.bank_account_id}`}
                        </td>
                        <td className="px-4 py-3 text-sm text-right font-medium text-gray-900">
                          ${deposit.total_amount.toFixed(2)}
                        </td>
                        <td className="px-4 py-3 text-sm text-right text-gray-600">
                          {deposit.payment_count}
                        </td>
                        <td className="px-4 py-3 text-sm text-center">
                          {deposit.is_reconciled ? (
                            <span className="px-2 py-1 text-xs rounded-full bg-green-100 text-green-800">
                              Reconciled
                            </span>
                          ) : (
                            <span className="px-2 py-1 text-xs rounded-full bg-yellow-100 text-yellow-800">
                              Pending
                            </span>
                          )}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            ) : (
              <p className="text-gray-500 text-center py-8">No deposits found</p>
            )}
          </div>
        </div>
      </div>
    </div>
  )
}

