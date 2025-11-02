'use client'

import { useEffect } from 'react'
import { useRouter } from 'next/navigation'
import Sidebar from '@/components/Sidebar'
import { CreditCard } from 'lucide-react'

export default function BillsPage() {
  const router = useRouter()

  useEffect(() => {
    const token = localStorage.getItem('access_token')
    if (!token) {
      router.push('/login')
      return
    }
  }, [])

  return (
    <div className="flex">
      <Sidebar />
      
      <main className="flex-1 bg-gray-50 p-8">
        <div className="max-w-7xl mx-auto">
          <h1 className="text-3xl font-bold text-gray-900 mb-8">Bills (Accounts Payable)</h1>
          
          <div className="bg-white rounded-lg shadow p-12 text-center">
            <CreditCard className="mx-auto text-gray-400 mb-4" size={64} />
            <p className="text-gray-600 text-lg mb-2">Bills Management Coming Soon</p>
            <p className="text-gray-500 text-sm">
              Track vendor bills and manage accounts payable
            </p>
          </div>
        </div>
      </main>
    </div>
  )
}






