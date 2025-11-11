'use client'

import { useEffect, useState } from 'react'
import { useRouter } from 'next/navigation'
import Sidebar from '@/components/Sidebar'
import { ArrowRight, DollarSign, CreditCard, TrendingUp } from 'lucide-react'

export default function PaymentsPage() {
  const router = useRouter()

  return (
    <div className="flex h-screen bg-gray-100">
      <Sidebar />
      <div className="flex-1 overflow-auto">
        <div className="p-8">
          <div className="mb-8">
            <h1 className="text-3xl font-bold text-gray-900">Payments</h1>
            <p className="text-gray-600 mt-1">Manage customer payments and vendor payments</p>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            {/* Payment Received Card */}
            <div className="bg-white rounded-lg shadow-md p-6 hover:shadow-lg transition-shadow cursor-pointer" onClick={() => router.push('/payments/received')}>
              <div className="flex items-center justify-between mb-4">
                <div className="flex items-center space-x-3">
                  <div className="bg-green-100 p-3 rounded-lg">
                    <DollarSign className="h-8 w-8 text-green-600" />
                  </div>
                  <div>
                    <h2 className="text-xl font-semibold text-gray-900">Payment Received</h2>
                    <p className="text-sm text-gray-600">Accounts Receivable</p>
                  </div>
                </div>
                <ArrowRight className="h-6 w-6 text-gray-400" />
              </div>
              <p className="text-gray-600 text-sm mb-4">
                Record customer payments, allocate to invoices, and manage undeposited funds.
              </p>
              <div className="flex items-center text-green-600 font-medium text-sm">
                <span>Manage Payments</span>
              </div>
            </div>

            {/* Payment Made Card */}
            <div className="bg-white rounded-lg shadow-md p-6 hover:shadow-lg transition-shadow cursor-pointer" onClick={() => router.push('/payments/made')}>
              <div className="flex items-center justify-between mb-4">
                <div className="flex items-center space-x-3">
                  <div className="bg-blue-100 p-3 rounded-lg">
                    <CreditCard className="h-8 w-8 text-blue-600" />
                  </div>
                  <div>
                    <h2 className="text-xl font-semibold text-gray-900">Payment Made</h2>
                    <p className="text-sm text-gray-600">Accounts Payable</p>
                  </div>
                </div>
                <ArrowRight className="h-6 w-6 text-gray-400" />
              </div>
              <p className="text-gray-600 text-sm mb-4">
                Pay vendor bills, allocate payments, and update accounts payable.
              </p>
              <div className="flex items-center text-blue-600 font-medium text-sm">
                <span>Manage Payments</span>
              </div>
            </div>

            {/* Deposits Card */}
            <div className="bg-white rounded-lg shadow-md p-6 hover:shadow-lg transition-shadow cursor-pointer" onClick={() => router.push('/payments/deposits')}>
              <div className="flex items-center justify-between mb-4">
                <div className="flex items-center space-x-3">
                  <div className="bg-purple-100 p-3 rounded-lg">
                    <TrendingUp className="h-8 w-8 text-purple-600" />
                  </div>
                  <div>
                    <h2 className="text-xl font-semibold text-gray-900">Deposits</h2>
                    <p className="text-sm text-gray-600">Undeposited Funds</p>
                  </div>
                </div>
                <ArrowRight className="h-6 w-6 text-gray-400" />
              </div>
              <p className="text-gray-600 text-sm mb-4">
                Deposit customer payments from Undeposited Funds to bank accounts.
              </p>
              <div className="flex items-center text-purple-600 font-medium text-sm">
                <span>Manage Deposits</span>
              </div>
            </div>

            {/* All Payments Card */}
            <div className="bg-white rounded-lg shadow-md p-6 hover:shadow-lg transition-shadow cursor-pointer" onClick={() => router.push('/payments/all')}>
              <div className="flex items-center justify-between mb-4">
                <div className="flex items-center space-x-3">
                  <div className="bg-gray-100 p-3 rounded-lg">
                    <DollarSign className="h-8 w-8 text-gray-600" />
                  </div>
                  <div>
                    <h2 className="text-xl font-semibold text-gray-900">All Payments</h2>
                    <p className="text-sm text-gray-600">View All Transactions</p>
                  </div>
                </div>
                <ArrowRight className="h-6 w-6 text-gray-400" />
              </div>
              <p className="text-gray-600 text-sm mb-4">
                View all payment transactions (received and made) in one place.
              </p>
              <div className="flex items-center text-gray-600 font-medium text-sm">
                <span>View All</span>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}
