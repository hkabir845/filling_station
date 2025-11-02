'use client'

import { useState, useEffect } from 'react'
import { useRouter } from 'next/navigation'
import Sidebar from '@/components/Sidebar'
import { Fuel, ShoppingCart, User, Droplet, Gauge, MapPin, Zap, Plus, Minus } from 'lucide-react'
import { useToast } from '@/components/Toast'

interface NozzleWithHierarchy {
  // Nozzle info
  id: number
  nozzle_number: string
  nozzle_name: string
  is_operational: string
  color_code: string | null
  
  // Meter info
  meter_id: number
  meter_number: string
  current_reading: number
  
  // Dispenser info
  dispenser_id: number
  dispenser_number: string
  dispenser_model: string | null
  
  // Island info
  island_id: number
  island_number: string
  island_name: string
  
  // Station info
  station_id: number
  station_number: string
  station_name: string
  
  // Tank & Product info
  tank_id: number
  tank_number: string
  tank_name: string
  current_stock: number
  capacity: number
  
  // Product info
  product_id: number
  product_name: string
  product_code: string
  unit_price: number
}

interface Customer {
  id: number
  customer_number: string
  display_name: string
}

export default function CashierPOSPage() {
  const router = useRouter()
  const toast = useToast()
  
  const [nozzles, setNozzles] = useState<NozzleWithHierarchy[]>([])
  const [customers, setCustomers] = useState<Customer[]>([])
  const [loading, setLoading] = useState(true)
  
  // Selected sale details
  const [selectedNozzle, setSelectedNozzle] = useState<NozzleWithHierarchy | null>(null)
  const [quantity, setQuantity] = useState('')
  const [amount, setAmount] = useState('')
  const [customerId, setCustomerId] = useState<number | null>(null)
  const [paymentMethod, setPaymentMethod] = useState('CASH')
  
  // Live preview
  const [afterSaleMeterReading, setAfterSaleMeterReading] = useState(0)
  const [afterSaleStock, setAfterSaleStock] = useState(0)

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
      
      // Fetch nozzles with full hierarchy
      const nozzlesResponse = await fetch('http://localhost:8000/api/nozzles/', {
        headers: { Authorization: `Bearer ${token}` }
      })
      
      // Fetch customers
      const customersResponse = await fetch('http://localhost:8000/api/customers/', {
        headers: { Authorization: `Bearer ${token}` }
      })
      
      if (nozzlesResponse.ok) {
        const nozzlesData = await nozzlesResponse.json()
        // TODO: Backend should return full hierarchy data
        // For now, we'll use the nozzle data as-is
        setNozzles(nozzlesData.filter((n: any) => n.is_operational === 'Y'))
      }
      
      if (customersResponse.ok) {
        setCustomers(await customersResponse.json())
      }
      
    } catch (error) {
      console.error('Error fetching data:', error)
      toast.error('Error loading POS data')
    } finally {
      setLoading(false)
    }
  }

  const handleNozzleSelect = (nozzle: NozzleWithHierarchy) => {
    setSelectedNozzle(nozzle)
    setQuantity('')
    setAmount('')
    setAfterSaleMeterReading(nozzle.current_reading || 0)
    setAfterSaleStock(nozzle.current_stock || 0)
  }

  const handleQuantityChange = (value: string) => {
    setQuantity(value)
    const qty = parseFloat(value) || 0
    
    if (selectedNozzle) {
      // Calculate amount
      const calculatedAmount = qty * selectedNozzle.unit_price
      setAmount(calculatedAmount.toFixed(2))
      
      // Update live preview
      setAfterSaleMeterReading((selectedNozzle.current_reading || 0) + qty)
      setAfterSaleStock((selectedNozzle.current_stock || 0) - qty)
    }
  }

  const handleAmountChange = (value: string) => {
    setAmount(value)
    const amt = parseFloat(value) || 0
    
    if (selectedNozzle && selectedNozzle.unit_price > 0) {
      // Calculate quantity
      const calculatedQty = amt / selectedNozzle.unit_price
      setQuantity(calculatedQty.toFixed(2))
      
      // Update live preview
      setAfterSaleMeterReading((selectedNozzle.current_reading || 0) + calculatedQty)
      setAfterSaleStock((selectedNozzle.current_stock || 0) - calculatedQty)
    }
  }

  const handleSale = async () => {
    if (!selectedNozzle || !quantity || !amount) {
      toast.error('Please fill all fields')
      return
    }

    if (parseFloat(quantity) <= 0) {
      toast.error('Quantity must be greater than 0')
      return
    }

    try {
      const token = localStorage.getItem('access_token')
      const response = await fetch('http://localhost:8000/api/cashier/sale', {
        method: 'POST',
        headers: {
          Authorization: `Bearer ${token}`,
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({
          nozzle_id: selectedNozzle.id,
          quantity: parseFloat(quantity),
          amount: parseFloat(amount),
          customer_id: customerId,
          payment_method: paymentMethod
        })
      })

      if (response.ok) {
        toast.success('Sale completed successfully!')
        // Refresh data to get updated readings and stock
        fetchData()
        // Reset form
        setQuantity('')
        setAmount('')
        setCustomerId(null)
        setPaymentMethod('CASH')
      } else {
        const error = await response.json()
        toast.error(error.detail || 'Sale failed')
      }
    } catch (error) {
      console.error('Error processing sale:', error)
      toast.error('Error processing sale')
    }
  }

  const getFillPercentage = (current: number, capacity: number) => {
    return capacity > 0 ? (current / capacity) * 100 : 0
  }

  const getFillColor = (percentage: number) => {
    if (percentage >= 75) return 'bg-green-500'
    if (percentage >= 50) return 'bg-blue-500'
    if (percentage >= 25) return 'bg-yellow-500'
    return 'bg-red-500'
  }

  return (
    <div className="flex h-screen bg-gray-100">
      <Sidebar />
      <div className="flex-1 overflow-auto p-8">
        <div className="mb-6">
          <h1 className="text-3xl font-bold text-gray-900">POS - Nozzle-Based Sales</h1>
          <p className="text-gray-600 mt-1">Select nozzle, enter quantity, complete sale</p>
        </div>

        {loading ? (
          <div className="flex justify-center items-center h-64">
            <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600"></div>
          </div>
        ) : (
          <div className="grid grid-cols-1 xl:grid-cols-3 gap-6">
            {/* Left: Nozzle Selection with Full Hierarchy */}
            <div className="xl:col-span-2">
              <div className="bg-white rounded-lg shadow p-6">
                <h2 className="text-xl font-bold mb-4">Select Nozzle</h2>
                
                {nozzles.length === 0 ? (
                  <div className="text-center py-12 text-gray-500">
                    <Fuel className="h-16 w-16 mx-auto mb-4 text-gray-300" />
                    <p>No active nozzles found</p>
                  </div>
                ) : (
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                    {nozzles.map((nozzle) => {
                      const fillPercentage = getFillPercentage(nozzle.current_stock || 0, nozzle.capacity || 1)
                      const fillColor = getFillColor(fillPercentage)
                      const isSelected = selectedNozzle?.id === nozzle.id
                      
                      return (
                        <button
                          key={nozzle.id}
                          onClick={() => handleNozzleSelect(nozzle)}
                          className={`p-4 border-2 rounded-lg text-left transition-all ${
                            isSelected
                              ? 'border-blue-500 bg-blue-50 shadow-lg'
                              : 'border-gray-200 hover:border-blue-300 hover:shadow'
                          }`}
                        >
                          {/* Header: Nozzle Number & Product */}
                          <div className="flex items-center justify-between mb-3">
                            <div className="flex items-center space-x-2">
                              <div 
                                className="w-3 h-3 rounded-full" 
                                style={{ backgroundColor: nozzle.color_code || '#3B82F6' }}
                              ></div>
                              <span className="font-bold text-lg">{nozzle.nozzle_number}</span>
                            </div>
                            <span className="text-xs font-semibold px-2 py-1 bg-green-100 text-green-800 rounded">
                              ${nozzle.unit_price}/L
                            </span>
                          </div>

                          {/* Product Name */}
                          <div className="mb-3 pb-3 border-b">
                            <p className="font-semibold text-gray-900">{nozzle.product_name}</p>
                          </div>

                          {/* Hierarchy Info */}
                          <div className="space-y-2 text-xs text-gray-600">
                            <div className="flex items-center space-x-2">
                              <MapPin className="h-3 w-3" />
                              <span>Island: {nozzle.island_number || 'N/A'}</span>
                            </div>
                            <div className="flex items-center space-x-2">
                              <Zap className="h-3 w-3" />
                              <span>Dispenser: {nozzle.dispenser_number || 'N/A'}</span>
                            </div>
                            <div className="flex items-center space-x-2">
                              <Gauge className="h-3 w-3" />
                              <span>Meter: {nozzle.meter_number || 'N/A'}</span>
                            </div>
                          </div>

                          {/* Meter Reading */}
                          <div className="mt-3 pt-3 border-t">
                            <div className="flex justify-between items-center">
                              <span className="text-xs text-gray-600">Meter Reading:</span>
                              <span className="font-bold text-sm">{Number(nozzle.current_reading || 0).toFixed(2)} L</span>
                            </div>
                          </div>

                          {/* Tank & Stock Info */}
                          <div className="mt-3 pt-3 border-t bg-gray-50 -mx-4 -mb-4 p-3 rounded-b-lg">
                            <div className="flex justify-between items-center mb-2">
                              <span className="text-xs text-gray-600">Tank: {nozzle.tank_number || 'N/A'}</span>
                              <span className="text-xs font-semibold">{fillPercentage.toFixed(1)}%</span>
                            </div>
                            
                            {/* Stock Progress Bar */}
                            <div className="w-full bg-gray-200 rounded-full h-2 mb-2">
                              <div 
                                className={`h-2 rounded-full transition-all ${fillColor}`}
                                style={{ width: `${Math.min(fillPercentage, 100)}%` }}
                              ></div>
                            </div>
                            
                            <div className="flex justify-between text-xs">
                              <span className="text-gray-600">Stock: {Number(nozzle.current_stock || 0).toFixed(0)} L</span>
                              <span className="text-gray-500">Capacity: {Number(nozzle.capacity || 0).toFixed(0)} L</span>
                            </div>
                          </div>
                        </button>
                      )
                    })}
                  </div>
                )}
              </div>
            </div>

            {/* Right: Sale Entry & Invoice Preview */}
            <div className="xl:col-span-1">
              {/* Sale Entry Form */}
              <div className="bg-white rounded-lg shadow p-6 mb-6">
                <h2 className="text-xl font-bold mb-4">Enter Sale</h2>
                
                {!selectedNozzle ? (
                  <div className="text-center py-12 text-gray-500">
                    <Fuel className="h-12 w-12 mx-auto mb-3 text-gray-300" />
                    <p className="text-sm">Select a nozzle to start</p>
                  </div>
                ) : (
                  <div className="space-y-4">
                    {/* Selected Nozzle Info */}
                    <div className="bg-blue-50 border border-blue-200 rounded-lg p-3">
                      <p className="text-sm font-semibold text-blue-900">{selectedNozzle.nozzle_number}</p>
                      <p className="text-xs text-blue-700">{selectedNozzle.product_name} - ${selectedNozzle.unit_price}/L</p>
                    </div>

                    {/* Quantity Input */}
                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-2">
                        Quantity (Liters) *
                      </label>
                      <input
                        type="number"
                        step="0.01"
                        min="0"
                        value={quantity}
                        onChange={(e) => handleQuantityChange(e.target.value)}
                        className="w-full px-4 py-3 text-lg border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500"
                        placeholder="0.00"
                      />
                    </div>

                    {/* Amount Input */}
                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-2">
                        Amount ($) *
                      </label>
                      <input
                        type="number"
                        step="0.01"
                        min="0"
                        value={amount}
                        onChange={(e) => handleAmountChange(e.target.value)}
                        className="w-full px-4 py-3 text-lg border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500"
                        placeholder="0.00"
                      />
                    </div>

                    {/* Customer Selection */}
                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-2">
                        Customer (Optional)
                      </label>
                      <select
                        value={customerId || ''}
                        onChange={(e) => setCustomerId(e.target.value ? parseInt(e.target.value) : null)}
                        className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500"
                      >
                        <option value="">Walk-in Customer</option>
                        {customers.map((customer) => (
                          <option key={customer.id} value={customer.id}>
                            {customer.display_name} ({customer.customer_number})
                          </option>
                        ))}
                      </select>
                    </div>

                    {/* Payment Method */}
                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-2">
                        Payment Method *
                      </label>
                      <select
                        value={paymentMethod}
                        onChange={(e) => setPaymentMethod(e.target.value)}
                        className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500"
                      >
                        <option value="CASH">Cash</option>
                        <option value="CARD">Card</option>
                        <option value="CREDIT">Credit</option>
                        <option value="MOBILE">Mobile Payment</option>
                      </select>
                    </div>

                    {/* Live Preview: Meter & Stock */}
                    {quantity && parseFloat(quantity) > 0 && (
                      <div className="bg-green-50 border border-green-200 rounded-lg p-4 space-y-3">
                        <h3 className="text-sm font-semibold text-green-900">Live Preview</h3>
                        
                        {/* Meter Reading */}
                        <div>
                          <div className="flex justify-between text-xs text-green-700 mb-1">
                            <span>Meter Reading:</span>
                          </div>
                          <div className="flex items-center justify-between">
                            <div className="text-center">
                              <p className="text-xs text-gray-600">Present</p>
                              <p className="text-lg font-bold text-gray-900">{Number(selectedNozzle.current_reading || 0).toFixed(2)}</p>
                            </div>
                            <Plus className="h-4 w-4 text-green-600" />
                            <div className="text-center">
                              <p className="text-xs text-gray-600">After Sale</p>
                              <p className="text-lg font-bold text-green-600">{Number(afterSaleMeterReading).toFixed(2)}</p>
                            </div>
                          </div>
                        </div>

                        {/* Tank Stock */}
                        <div className="pt-3 border-t border-green-200">
                          <div className="flex justify-between text-xs text-green-700 mb-1">
                            <span>Tank Stock:</span>
                          </div>
                          <div className="flex items-center justify-between">
                            <div className="text-center">
                              <p className="text-xs text-gray-600">Present</p>
                              <p className="text-lg font-bold text-gray-900">{Number(selectedNozzle.current_stock || 0).toFixed(0)} L</p>
                            </div>
                            <Minus className="h-4 w-4 text-orange-600" />
                            <div className="text-center">
                              <p className="text-xs text-gray-600">After Sale</p>
                              <p className={`text-lg font-bold ${afterSaleStock < 0 ? 'text-red-600' : 'text-orange-600'}`}>
                                {Number(afterSaleStock).toFixed(0)} L
                              </p>
                            </div>
                          </div>
                          
                          {afterSaleStock < 0 && (
                            <div className="mt-2 text-xs text-red-600 flex items-center space-x-1">
                              <span>⚠️ Warning: Stock will go negative!</span>
                            </div>
                          )}
                        </div>
                      </div>
                    )}

                    {/* Complete Sale Button */}
                    <button
                      onClick={handleSale}
                      disabled={!quantity || !amount || parseFloat(quantity) <= 0}
                      className="w-full py-3 bg-green-600 text-white font-bold rounded-lg hover:bg-green-700 disabled:bg-gray-300 disabled:cursor-not-allowed transition-colors flex items-center justify-center space-x-2"
                    >
                      <ShoppingCart className="h-5 w-5" />
                      <span>Complete Sale - ${amount || '0.00'}</span>
                    </button>
                  </div>
                )}
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  )
}
