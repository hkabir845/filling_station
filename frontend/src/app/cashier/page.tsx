"use client"

import { useEffect, useMemo, useState } from "react"
import Sidebar from "@/components/Sidebar"
import { useRouter } from "next/navigation"
import { useToast } from "@/components/Toast"
import Modal from "@/components/ui/Modal"
import {
  CheckCircle,
  Fuel,
  Loader2,
  LogOut,
  PlusCircle,
  Search,
  ShoppingCart,
  X,
  XCircle,
} from "lucide-react"

type ActiveTab = "fuel" | "general"

type Company = {
  id: number
  company_name: string
  address?: string
}

type Customer = {
  id: number
  display_name: string
}

type Nozzle = {
  id: number
  nozzle_number: string
  nozzle_name?: string
  product_name: string
  product_price: number
  product_unit?: string
  station_name?: string
  station_number?: string
  island_name?: string
  island_number?: string
  dispenser_name?: string
  dispenser_number?: string
  meter_name?: string
  meter_number?: string
  current_reading?: number
  current_stock?: number
  tank_id?: number
  tank_name?: string
  tank_number?: string
  tank_capacity?: number
  color_code?: string
  is_operational?: boolean
}

type POSItem = {
  id: number
  name: string
  item_type: string
  pos_category?: string
  unit?: string
  unit_price?: number
  quantity_on_hand?: number
  barcode?: string
}

type CartEntry = {
  item: POSItem
  quantity: number
  unitPrice: number
  discountPercent: number
}

type CartTotals = {
  subtotal: number
  discountTotal: number
  paymentTotal: number
  total: number
  hasNegativeTotal: boolean
}

const roundTwo = (value: number) =>
  Math.round((value + Number.EPSILON) * 100) / 100

const computeCartTotals = (entries: CartEntry[]): CartTotals => {
  if (!entries.length) {
    return {
      subtotal: 0,
      discountTotal: 0,
      paymentTotal: 0,
      total: 0,
      hasNegativeTotal: false,
    }
  }

  let subtotal = 0
  let discountTotal = 0
  let paymentTotal = 0

  for (const entry of entries) {
    const { item, quantity, unitPrice, discountPercent } = entry
    const lineAmount = roundTwo(quantity * unitPrice)

    if (item.item_type === "discount") {
      discountTotal += Math.abs(lineAmount)
      continue
    }

    if (item.item_type === "payment") {
      paymentTotal += Math.abs(lineAmount)
      continue
    }

    subtotal += lineAmount

    if (discountPercent > 0) {
      discountTotal += roundTwo(lineAmount * (discountPercent / 100))
    }
  }

  const total = roundTwo(subtotal - discountTotal - paymentTotal)

  return {
    subtotal: roundTwo(subtotal),
    discountTotal: roundTwo(discountTotal),
    paymentTotal: roundTwo(paymentTotal),
    total,
    hasNegativeTotal: total < 0,
  }
}

export default function CashierPOSPage() {
  const router = useRouter()
  const toast = useToast()

  const [loading, setLoading] = useState(true)
  const [activeTab, setActiveTab] = useState<ActiveTab>("fuel")

  const [company, setCompany] = useState<Company | null>(null)
  const [customers, setCustomers] = useState<Customer[]>([])
  const [nozzles, setNozzles] = useState<Nozzle[]>([])
  const [posItems, setPosItems] = useState<POSItem[]>([])

  const [selectedNozzle, setSelectedNozzle] = useState<Nozzle | null>(null)
  const [quantity, setQuantity] = useState("")
  const [amount, setAmount] = useState("")
  const [customerId, setCustomerId] = useState<number | null>(null)
  const [paymentMethod, setPaymentMethod] = useState("CASH")
  const [vehiclePlate, setVehiclePlate] = useState("")

  const [cartEntries, setCartEntries] = useState<CartEntry[]>([])
  const [itemSearch, setItemSearch] = useState("")
  const [showInvoicePreview, setShowInvoicePreview] = useState(false)

  useEffect(() => {
    const token = localStorage.getItem("access_token")
    if (!token) {
      router.push("/login")
      return
    }

    loadInitialData()
  }, [router])

  const loadInitialData = async () => {
    setLoading(true)
    try {
      const token = localStorage.getItem("access_token")
      if (!token) {
        router.push("/login")
        return
      }

      const baseUrl =
        process.env.NEXT_PUBLIC_API_BASE_URL || "http://localhost:8000/api"

      const headers = {
        Authorization: `Bearer ${token}`,
        "Content-Type": "application/json",
        Accept: "application/json",
      }

      const [nozzleRes, customerRes, companyRes, itemRes] = await Promise.all([
        fetch(`${baseUrl}/nozzles/details`, { headers }),
        fetch(`${baseUrl}/customers/`, { headers }),
        fetch(`${baseUrl}/companies/current`, { headers }),
        fetch(`${baseUrl}/items?pos_only=true`, { headers }),
      ])

      if (
        nozzleRes.status === 401 ||
        customerRes.status === 401 ||
        companyRes.status === 401 ||
        itemRes.status === 401
      ) {
        localStorage.removeItem("access_token")
        router.push("/login")
        toast.error("Session expired. Please login again.")
        return
      }

      if (nozzleRes.ok) {
        const data = await nozzleRes.json()
        setNozzles(data)
        if (data.length > 0) {
          setSelectedNozzle(data[0])
        }
      }

      if (customerRes.ok) {
        const data = await customerRes.json()
        setCustomers(data)
      }

      if (companyRes.ok) {
        const data = await companyRes.json()
        setCompany(data)
      }

      if (itemRes.ok) {
        const data = await itemRes.json()
        setPosItems(data.items || data)
      }
    } catch (error) {
      console.error("Error loading cashier data", error)
      toast.error("Unable to load POS data. Please try again.")
    } finally {
      setLoading(false)
    }
  }

  const handleTabChange = (nextTab: ActiveTab) => {
    setActiveTab(nextTab)
    if (nextTab === "fuel") {
      setCartEntries([])
      setItemSearch("")
    } else {
      setQuantity("")
      setAmount("")
    }
  }

  const handleNozzleSelect = (nozzle: Nozzle) => {
    setSelectedNozzle(nozzle)
    setQuantity("")
    setAmount("")
  }

  const handleQuantityChange = (value: string) => {
    if (!selectedNozzle) {
      setQuantity(value)
      return
    }

    const safeValue = value.replace(/[^0-9.]/g, "")
    setQuantity(safeValue)

    if (!safeValue) {
      setAmount("")
      return
    }

    const qty = parseFloat(safeValue)
    const price = selectedNozzle.product_price || 0
    setAmount(price ? roundTwo(qty * price).toString() : "")
  }

  const handleAmountChange = (value: string) => {
    if (!selectedNozzle) {
      setAmount(value)
      return
    }

    const safeValue = value.replace(/[^0-9.]/g, "")
    setAmount(safeValue)

    if (!safeValue) {
      setQuantity("")
      return
    }

    const amountNumber = parseFloat(safeValue)
    const price = selectedNozzle.product_price || 0
    const qty = price > 0 ? roundTwo(amountNumber / price) : 0
    setQuantity(qty ? qty.toString() : "")
  }

  const addItemToCart = (item: POSItem) => {
    setCartEntries(prev => {
      const existing = prev.find(entry => entry.item.id === item.id)
      if (existing) {
        return prev.map(entry =>
          entry.item.id === item.id
            ? {
                ...entry,
                quantity: roundTwo(entry.quantity + 1),
                unitPrice: entry.unitPrice || item.unit_price || 0,
              }
            : entry
        )
      }

      return [
        ...prev,
        {
          item,
          quantity: 1,
          unitPrice: item.unit_price || 0,
          discountPercent: 0,
        },
      ]
    })
  }

  const updateCartQuantity = (itemId: number, value: number) => {
    setCartEntries(prev =>
      prev.map(entry =>
        entry.item.id === itemId
          ? { ...entry, quantity: Math.max(value, 0) }
          : entry
      )
    )
  }

  const updateCartPrice = (itemId: number, value: number) => {
    setCartEntries(prev =>
      prev.map(entry =>
        entry.item.id === itemId
          ? { ...entry, unitPrice: Math.max(value, 0) }
          : entry
      )
    )
  }

  const updateCartDiscount = (itemId: number, value: number) => {
    setCartEntries(prev =>
      prev.map(entry =>
        entry.item.id === itemId
          ? {
              ...entry,
              discountPercent: Math.min(Math.max(value, 0), 100),
            }
          : entry
      )
    )
  }

  const removeCartItem = (itemId: number) => {
    setCartEntries(prev => prev.filter(entry => entry.item.id !== itemId))
  }

  const cartTotals = useMemo(
    () => computeCartTotals(cartEntries),
    [cartEntries]
  )

  const selectedUnit = selectedNozzle?.product_unit || "L"
  const unitPrice = selectedNozzle?.product_price || 0
  const quantityNumber = quantity ? parseFloat(quantity) || 0 : 0
  const computedAmount = roundTwo(quantityNumber * unitPrice)
  const amountNumber = amount ? parseFloat(amount) || 0 : computedAmount
  const meterStart = selectedNozzle?.current_reading || 0
  const meterProjected = roundTwo(meterStart + quantityNumber)
  const tankStart = selectedNozzle?.current_stock || 0
  const tankProjected = roundTwo(Math.max(tankStart - quantityNumber, 0))
  const tankCapacity = selectedNozzle?.tank_capacity || 0
  const tankFillPercent =
    tankCapacity > 0 ? Math.max(0, Math.min(100, (tankStart / tankCapacity) * 100)) : 0
  const tankProjectedPercent =
    tankCapacity > 0
      ? Math.max(0, Math.min(100, (tankProjected / tankCapacity) * 100))
      : 0
  const shouldShowLivePreview = !!selectedNozzle && quantityNumber > 0

  const filteredItems = useMemo(() => {
    if (!itemSearch) return posItems
    const keyword = itemSearch.toLowerCase()
    return posItems.filter(item =>
      [
        item.name,
        item.pos_category || "",
        item.barcode || "",
        item.item_type || "",
      ]
        .join(" ")
        .toLowerCase()
        .includes(keyword)
    )
  }, [itemSearch, posItems])

  const handleFuelSale = async () => {
    if (!selectedNozzle || !quantity || !amount) {
      toast.error("Select nozzle, quantity, and amount before completing the sale.")
      return
    }

    const qty = parseFloat(quantity)
    if (!qty || qty <= 0) {
      toast.error("Quantity must be greater than zero.")
      return
    }

    try {
      const token = localStorage.getItem("access_token")
      const baseUrl =
        process.env.NEXT_PUBLIC_API_BASE_URL || "http://localhost:8000/api"

      const response = await fetch(`${baseUrl}/cashier/sale`, {
        method: "POST",
        headers: {
          Authorization: `Bearer ${token}`,
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          nozzle_id: selectedNozzle.id,
          quantity: qty,
          amount: parseFloat(amount),
          customer_id: customerId,
          payment_method: paymentMethod,
        }),
      })

      if (!response.ok) {
        const error = await response.json().catch(() => null)
        throw new Error(error?.detail || "Fuel sale failed.")
      }

      toast.success("Fuel sale completed successfully.")
      setQuantity("")
      setAmount("")
      setCustomerId(null)
      setPaymentMethod("CASH")
      setVehiclePlate("")
      setShowInvoicePreview(false)
      await loadInitialData()
    } catch (error) {
      console.error("Fuel sale error", error)
      toast.error(
        error instanceof Error ? error.message : "Fuel sale failed. Please retry."
      )
    }
  }

  const handleGeneralSale = async () => {
    if (!cartEntries.length) {
      toast.error("Add items to the cart before completing the sale.")
      return
    }

    if (cartTotals.hasNegativeTotal || cartTotals.total <= 0) {
      toast.error("Total must be positive to complete the sale.")
      return
    }

    try {
      const token = localStorage.getItem("access_token")
      const baseUrl =
        process.env.NEXT_PUBLIC_API_BASE_URL || "http://localhost:8000/api"

      const payload = {
        sale_type: "general",
        customer_id: customerId,
        payment_method: paymentMethod,
        items: cartEntries.map(entry => ({
          item_id: entry.item.id,
          quantity: roundTwo(Math.max(entry.quantity, 0)),
          unit_price: roundTwo(Math.max(entry.unitPrice, 0)),
          discount_percent:
            entry.item.item_type === "discount" ||
            entry.item.item_type === "payment"
              ? 0
              : Math.min(Math.max(entry.discountPercent, 0), 100),
        })),
      }

      const response = await fetch(`${baseUrl}/cashier/pos`, {
        method: "POST",
        headers: {
          Authorization: `Bearer ${token}`,
          "Content-Type": "application/json",
        },
        body: JSON.stringify(payload),
      })

      if (!response.ok) {
        const error = await response.json().catch(() => null)
        throw new Error(error?.detail || "Sale failed.")
      }

      toast.success("Sale completed successfully.")
      setCartEntries([])
      setCustomerId(null)
      setPaymentMethod("CASH")
      await loadInitialData()
    } catch (error) {
      console.error("General sale error", error)
      toast.error(
        error instanceof Error
          ? error.message
          : "Sale could not be completed. Please retry."
      )
    }
  }

  const handleCompleteSale = async () => {
    if (activeTab === "fuel") {
      await handleFuelSale()
    } else {
      await handleGeneralSale()
    }
  }

  const handleLogout = () => {
    localStorage.removeItem("access_token")
    localStorage.removeItem("refresh_token")
    localStorage.removeItem("user")
    router.push("/login")
  }

  if (loading) {
    return (
      <div className="flex h-screen bg-gradient-to-br from-gray-50 to-gray-100">
        <Sidebar />
        <div className="flex flex-1 items-center justify-center">
          <Loader2 className="h-10 w-10 animate-spin text-blue-600" />
        </div>
      </div>
    )
  }

  return (
    <div className="flex h-screen bg-gradient-to-br from-gray-50 to-gray-100">
      <Sidebar />

      <div className="flex flex-1 flex-col overflow-hidden">
        <header className="flex flex-col gap-4 border-b border-gray-200 bg-white/80 px-6 py-4 backdrop-blur">
          <div className="flex flex-col gap-2 lg:flex-row lg:items-center lg:justify-between">
            <div>
              <h1 className="text-2xl font-semibold text-gray-900 lg:text-3xl">
                {activeTab === "fuel"
                  ? "POS - Fuel Sales"
                  : "POS - Products & Services"}
              </h1>
              <p className="text-sm text-gray-500">
                {activeTab === "fuel"
                  ? "Select a nozzle, enter quantity and complete the fuel sale."
                  : "Browse catalog items, build the cart and complete the invoice."}
              </p>
            </div>
            <div className="flex items-center gap-4">
              {company && (
                <div className="text-right text-sm text-gray-500">
                  <p className="font-medium text-gray-700">{company.company_name}</p>
                  {company.address && <p>{company.address}</p>}
                </div>
              )}
              <button
                onClick={handleLogout}
                className="inline-flex items-center gap-2 rounded-lg border border-red-200 px-3 py-2 text-sm font-medium text-red-600 hover:bg-red-50"
              >
                <LogOut className="h-4 w-4" />
                Logout
              </button>
            </div>
          </div>

          <div className="flex gap-2">
            <button
              onClick={() => handleTabChange("fuel")}
              className={`rounded-lg px-4 py-2 text-sm font-semibold transition ${
                activeTab === "fuel"
                  ? "bg-blue-600 text-white shadow-lg"
                  : "bg-white text-gray-600 hover:bg-blue-50"
              }`}
            >
              Fuel Sale
            </button>
            <button
              onClick={() => handleTabChange("general")}
              className={`rounded-lg px-4 py-2 text-sm font-semibold transition ${
                activeTab === "general"
                  ? "bg-blue-600 text-white shadow-lg"
                  : "bg-white text-gray-600 hover:bg-blue-50"
              }`}
            >
              General Products
            </button>
          </div>
        </header>

        <main className="flex-1 overflow-auto px-6 py-6">
          {activeTab === "fuel" ? (
            <div className="grid gap-5 lg:grid-cols-[2fr,1fr]">
              <section className="space-y-4">
                <div className="flex items-center justify-between">
                  <h2 className="text-lg font-semibold text-gray-900">Nozzles</h2>
                  <span className="text-sm text-gray-500">
                    {nozzles.length} nozzle{nozzles.length === 1 ? "" : "s"}
                  </span>
                </div>

                <div className="grid gap-3 sm:grid-cols-2 xl:grid-cols-3">
                  {nozzles.map(nozzle => {
                    const isSelected = selectedNozzle?.id === nozzle.id
                    const capacity = nozzle.tank_capacity || 0
                    const baseStock = Number(nozzle.current_stock || 0)
                    const baseReading = Number(nozzle.current_reading || 0)
                    const liveStock = isSelected ? tankProjected : baseStock
                    const liveReading = isSelected ? meterProjected : baseReading
                    const fillPercent =
                      capacity > 0
                        ? Math.max(0, Math.min(100, (liveStock / capacity) * 100))
                        : 0

                    return (
                      <button
                        key={nozzle.id}
                        type="button"
                        onClick={() => handleNozzleSelect(nozzle)}
                        className={`relative rounded-xl border p-4 text-left transition ${
                          isSelected
                            ? "border-blue-500 bg-blue-50 shadow-lg"
                            : "border-gray-200 bg-white hover:border-blue-200"
                        }`}
                      >
                        <div className="flex items-center justify-between">
                          <div>
                            <p className="text-sm font-semibold text-gray-700">
                              {nozzle.nozzle_number}
                            </p>
                            {nozzle.nozzle_name && (
                              <p className="text-xs text-gray-500">{nozzle.nozzle_name}</p>
                            )}
                            <p className="text-xs text-gray-500">
                              {[nozzle.station_name, nozzle.island_name, nozzle.dispenser_name]
                                .filter(Boolean)
                                .join(" • ")}
                            </p>
                          </div>
                          <Fuel className="h-5 w-5 text-blue-500" />
                        </div>

                        <div className="mt-3 space-y-2 text-sm text-gray-600">
                          <div className="flex items-start justify-between gap-3">
                            <p className="font-semibold text-gray-800">
                              {nozzle.product_name}
                            </p>
                            <p className="text-sm font-semibold text-gray-800">
                              ৳{Number(nozzle.product_price || 0).toFixed(2)} /{" "}
                              {nozzle.product_unit || "L"}
                            </p>
                          </div>
                          <div className="grid grid-cols-2 gap-2 pt-2 text-xs">
                            <div>
                              <p className="text-gray-500">Meter</p>
                              <p className="font-medium text-gray-700">
                                {nozzle.meter_number || "-"}
                              </p>
                              <div className="mt-1 flex items-center gap-2 text-[11px] text-gray-500">
                                <span className="inline-flex items-center gap-1">
                                  <XCircle className="h-3 w-3 text-red-500" />
                                  {baseReading.toFixed(2)}
                                </span>
                                <span className="inline-flex items-center gap-1">
                                  <CheckCircle className="h-3 w-3 text-emerald-500" />
                                  {liveReading.toFixed(2)}
                                </span>
                              </div>
                            </div>
                            <div>
                              <p className="text-gray-500">Tank</p>
                              <p className="font-medium text-gray-700">
                                {nozzle.tank_number || "-"}
                              </p>
                              <div className="mt-1 flex items-center gap-2 text-[11px] text-gray-500">
                                <span className="inline-flex items-center gap-1">
                                  <XCircle className="h-3 w-3 text-red-500" />
                                  {baseStock.toFixed(2)}
                                </span>
                                <span className="inline-flex items-center gap-1">
                                  <CheckCircle className="h-3 w-3 text-emerald-500" />
                                  {liveStock.toFixed(2)}
                                </span>
                              </div>
                            </div>
                          </div>
                        </div>

                        <div className="mt-3 h-1.5 rounded-full bg-gray-100">
                          <div
                            className="h-1.5 rounded-full bg-blue-500 transition-all"
                            style={{ width: `${fillPercent}%` }}
                          />
                        </div>
                      </button>
                    )
                  })}

                  {!nozzles.length && (
                    <div className="rounded-xl border border-dashed border-gray-300 p-8 text-center text-sm text-gray-500">
                      No nozzles configured yet.
                    </div>
                  )}
                </div>

              </section>

              <section className="space-y-4">
                <div className="rounded-xl border border-gray-200 bg-white p-5 shadow-sm">
                  <h2 className="text-lg font-semibold text-gray-900">Fuel Sale</h2>
                  {selectedNozzle ? (
                    <div className="mt-4 space-y-4">
                      <div className="rounded-lg bg-blue-50 p-3 text-sm text-blue-700">
                        {selectedNozzle.product_name} — ৳
                        {Number(selectedNozzle.product_price || 0).toFixed(2)} per{" "}
                        {selectedNozzle.product_unit || "L"}
                      </div>

                      <div className="space-y-2">
                        <label className="text-sm font-medium text-gray-600">
                          Quantity ({selectedNozzle.product_unit || "L"})
                        </label>
                        <input
                          type="number"
                          min="0"
                          step="0.01"
                          value={quantity}
                          onChange={event => handleQuantityChange(event.target.value)}
                          className="w-full rounded-lg border border-gray-300 px-3 py-2 focus:border-blue-500 focus:outline-none focus:ring-2 focus:ring-blue-200"
                        />
                      </div>

                      <div className="space-y-2">
                        <label className="text-sm font-medium text-gray-600">
                          Amount (৳)
                        </label>
                        <input
                          type="number"
                          min="0"
                          step="0.01"
                          value={amount}
                          onChange={event => handleAmountChange(event.target.value)}
                          className="w-full rounded-lg border border-gray-300 px-3 py-2 focus:border-blue-500 focus:outline-none focus:ring-2 focus:ring-blue-200"
                        />
                      </div>

                      <div className="space-y-2">
                        <label className="text-sm font-medium text-gray-600">
                          Customer (optional)
                        </label>
                        <select
                          value={customerId || ""}
                          onChange={event =>
                            setCustomerId(
                              event.target.value ? Number(event.target.value) : null
                            )
                          }
                          className="w-full rounded-lg border border-gray-300 px-3 py-2 focus:border-blue-500 focus:outline-none focus:ring-2 focus:ring-blue-200"
                        >
                          <option value="">Walk-in</option>
                          {customers.map(customer => (
                            <option key={customer.id} value={customer.id}>
                              {customer.display_name}
                            </option>
                          ))}
                        </select>
                      </div>

                      <div className="space-y-2">
                        <label className="text-sm font-medium text-gray-600">
                          Payment method
                        </label>
                        <select
                          value={paymentMethod}
                          onChange={event => setPaymentMethod(event.target.value)}
                          className="w-full rounded-lg border border-gray-300 px-3 py-2 focus:border-blue-500 focus:outline-none focus:ring-2 focus:ring-blue-200"
                        >
                          <option value="CASH">Cash</option>
                          <option value="CARD">Card</option>
                          <option value="TRANSFER">Bank Transfer</option>
                          <option value="MOBILE_MONEY">Mobile Money</option>
                        </select>
                      </div>

                      <div className="space-y-2">
                        <label className="text-sm font-medium text-gray-600">
                          Vehicle plate number (optional)
                        </label>
                        <input
                          type="text"
                          value={vehiclePlate}
                          onChange={event => setVehiclePlate(event.target.value)}
                          placeholder="E.g. DHA-1234"
                          className="w-full rounded-lg border border-gray-300 px-3 py-2 focus:border-blue-500 focus:outline-none focus:ring-2 focus:ring-blue-200"
                        />
                      </div>

                      {shouldShowLivePreview && (
                        <div className="rounded-lg border border-gray-200 bg-gray-50 p-4 text-sm text-gray-700 shadow-sm">
                          <div className="grid gap-4 md:grid-cols-2">
                            <div>
                              <p className="text-xs font-semibold uppercase text-gray-500">
                                Meter Reading ({selectedUnit})
                              </p>
                              <div className="mt-2 grid grid-cols-2 gap-3">
                                <div>
                                  <p className="text-gray-500">Before Sale</p>
                                  <p className="font-semibold text-gray-900">
                                    {meterStart.toFixed(2)}
                                  </p>
                                </div>
                                <div>
                                  <p className="text-gray-500">After Sale</p>
                                  <p className="font-semibold text-gray-900">
                                    {meterProjected.toFixed(2)}
                                  </p>
                                </div>
                              </div>
                            </div>
                            <div>
                              <p className="text-xs font-semibold uppercase text-gray-500">
                                Tank Stock ({selectedUnit})
                              </p>
                              <div className="mt-2 grid grid-cols-2 gap-3">
                                <div>
                                  <p className="text-gray-500">Before Sale</p>
                                  <p className="font-semibold text-gray-900">
                                    {tankStart.toFixed(2)}
                                  </p>
                                </div>
                                <div>
                                  <p className="text-gray-500">After Sale</p>
                                  <p className="font-semibold text-gray-900">
                                    {tankProjected.toFixed(2)}
                                  </p>
                                </div>
                              </div>
                            </div>
                          </div>
                        </div>
                      )}

                      <div className="flex flex-col gap-2 sm:flex-row">
                        <button
                          type="button"
                          onClick={() => setShowInvoicePreview(prev => !prev)}
                          className="inline-flex w-full items-center justify-center gap-2 rounded-lg border border-blue-200 px-4 py-2 text-sm font-semibold text-blue-600 hover:bg-blue-50 disabled:cursor-not-allowed disabled:border-gray-200 disabled:text-gray-400"
                          disabled={!selectedNozzle || quantityNumber <= 0}
                        >
                          Invoice Preview
                        </button>
                        <button
                          type="button"
                          onClick={handleFuelSale}
                          className="inline-flex w-full items-center justify-center gap-2 rounded-lg bg-blue-600 px-4 py-2 text-sm font-semibold text-white shadow-lg hover:bg-blue-700 disabled:cursor-not-allowed disabled:bg-gray-300"
                          disabled={!quantity || !amount || parseFloat(quantity) <= 0}
                        >
                          <Fuel className="h-4 w-4" />
                          Complete Fuel Sale
                        </button>
                      </div>
                    </div>
                  ) : (
                    <div className="mt-4 rounded-lg border border-dashed border-gray-300 p-6 text-center text-sm text-gray-500">
                      Select a nozzle to begin a sale.
                    </div>
                  )}
                </div>
              </section>
            </div>
          ) : (
            <div className="grid gap-5 lg:grid-cols-[2fr,1fr]">
              <section className="space-y-4">
                <div className="rounded-xl border border-gray-200 bg-white p-5 shadow-sm">
                  <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
                    <h2 className="text-lg font-semibold text-gray-900">
                      Products & Services
                    </h2>
                    <div className="relative w-full sm:w-72">
                      <Search className="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-gray-400" />
                      <input
                        type="text"
                        value={itemSearch}
                        onChange={event => setItemSearch(event.target.value)}
                        placeholder="Search products, services, or scan barcode"
                        className="w-full rounded-lg border border-gray-300 px-10 py-2 text-sm focus:border-blue-500 focus:outline-none focus:ring-2 focus:ring-blue-200"
                      />
                    </div>
                  </div>

                  <div className="grid gap-3 sm:grid-cols-2 xl:grid-cols-3">
                    {filteredItems.map(item => (
                      <button
                        key={item.id}
                        type="button"
                        onClick={() => addItemToCart(item)}
                        className="rounded-xl border border-gray-200 bg-white p-4 text-left transition hover:border-blue-200 hover:shadow"
                      >
                        <div className="flex items-start justify-between gap-3">
                          <div>
                            <p className="text-sm font-semibold text-gray-800">{item.name}</p>
                            <p className="text-xs uppercase text-gray-500">
                              {item.item_type.replace(/_/g, " ")}
                            </p>
                            {item.pos_category && (
                              <p className="text-xs text-gray-400">{item.pos_category}</p>
                            )}
                          </div>
                          <PlusCircle className="h-5 w-5 text-blue-500" />
                        </div>
                        <p className="mt-3 text-sm font-semibold text-gray-800">
                          ৳{Number(item.unit_price || 0).toFixed(2)}
                        </p>
                        {item.quantity_on_hand !== undefined && (
                          <p className="text-xs text-gray-500">
                            In stock: {Number(item.quantity_on_hand).toFixed(2)} {item.unit}
                          </p>
                        )}
                      </button>
                    ))}

                    {!filteredItems.length && (
                      <div className="rounded-xl border border-dashed border-gray-300 p-8 text-center text-sm text-gray-500">
                        No matching items found.
                      </div>
                    )}
                  </div>
                </div>
              </section>

              <section className="space-y-4">
                <div className="rounded-xl border border-gray-200 bg-white p-5 shadow-sm">
                  <div className="flex items-center justify-between">
                    <h2 className="text-lg font-semibold text-gray-900">Cart</h2>
                    {!!cartEntries.length && (
                      <button
                        type="button"
                        onClick={() => setCartEntries([])}
                        className="text-sm font-medium text-red-600 hover:text-red-700"
                      >
                        Clear
                      </button>
                    )}
                  </div>

                  {!cartEntries.length ? (
                    <div className="mt-4 rounded-lg border border-dashed border-gray-300 p-6 text-center text-sm text-gray-500">
                      Add products from the catalog to begin a sale.
                    </div>
                  ) : (
                    <div className="mt-4 space-y-4">
                      {cartEntries.map(entry => {
                        const lineAmount = roundTwo(entry.quantity * entry.unitPrice)
                        const isAdjustment =
                          entry.item.item_type === "discount" ||
                          entry.item.item_type === "payment"

                        return (
                          <div
                            key={entry.item.id}
                            className="rounded-lg border border-gray-200 p-4"
                          >
                            <div className="flex items-start justify-between gap-3">
                              <div>
                                <p className="text-sm font-semibold text-gray-900">
                                  {entry.item.name}
                                </p>
                                <p className="text-xs uppercase text-gray-500">
                                  {entry.item.item_type.replace(/_/g, " ")}
                                </p>
                              </div>
                              <button
                                type="button"
                                onClick={() => removeCartItem(entry.item.id)}
                                className="text-gray-400 hover:text-red-600"
                              >
                                <X className="h-4 w-4" />
                              </button>
                            </div>

                            <div className="mt-3 grid gap-3 sm:grid-cols-3">
                              <div>
                                <label className="block text-xs font-semibold text-gray-500">
                                  Quantity
                                </label>
                                <input
                                  type="number"
                                  min="0"
                                  step="0.01"
                                  value={entry.quantity}
                                  onChange={event =>
                                    updateCartQuantity(
                                      entry.item.id,
                                      parseFloat(event.target.value) || 0
                                    )
                                  }
                                  className="w-full rounded-lg border border-gray-300 px-2 py-1 text-sm focus:border-blue-500 focus:outline-none focus:ring-2 focus:ring-blue-200"
                                />
                              </div>

                              <div>
                                <label className="block text-xs font-semibold text-gray-500">
                                  Unit Price (৳)
                                </label>
                                <input
                                  type="number"
                                  min="0"
                                  step="0.01"
                                  value={entry.unitPrice}
                                  onChange={event =>
                                    updateCartPrice(
                                      entry.item.id,
                                      parseFloat(event.target.value) || 0
                                    )
                                  }
                                  className="w-full rounded-lg border border-gray-300 px-2 py-1 text-sm focus:border-blue-500 focus:outline-none focus:ring-2 focus:ring-blue-200"
                                />
                              </div>

                              {!isAdjustment && (
                                <div>
                                  <label className="block text-xs font-semibold text-gray-500">
                                    Discount %
                                  </label>
                                  <input
                                    type="number"
                                    min="0"
                                    max="100"
                                    step="0.1"
                                    value={entry.discountPercent}
                                    onChange={event =>
                                      updateCartDiscount(
                                        entry.item.id,
                                        parseFloat(event.target.value) || 0
                                      )
                                    }
                                    className="w-full rounded-lg border border-gray-300 px-2 py-1 text-sm focus:border-blue-500 focus:outline-none focus:ring-2 focus:ring-blue-200"
                                  />
                                </div>
                              )}
                            </div>

                            <div className="mt-3 flex items-center justify-between text-sm">
                              <span className="text-gray-500">Line total</span>
                              <span
                                className={`text-base font-semibold ${
                                  lineAmount < 0 ? "text-red-600" : "text-green-600"
                                }`}
                              >
                                ৳{lineAmount.toFixed(2)}
                              </span>
                            </div>
                          </div>
                        )
                      })}

                      <div className="space-y-2 rounded-lg border border-gray-200 bg-gray-50 p-4 text-sm">
                        <div className="flex items-center justify-between">
                          <span className="text-gray-600">Subtotal</span>
                          <span className="font-semibold text-gray-900">
                            ৳{cartTotals.subtotal.toFixed(2)}
                          </span>
                        </div>
                        <div className="flex items-center justify-between">
                          <span className="text-gray-600">Discounts</span>
                          <span className="font-semibold text-red-600">
                            -৳{cartTotals.discountTotal.toFixed(2)}
                          </span>
                        </div>
                        {cartTotals.paymentTotal > 0 && (
                          <div className="flex items-center justify-between">
                            <span className="text-gray-600">Payments / Deposits</span>
                            <span className="font-semibold text-orange-600">
                              -৳{cartTotals.paymentTotal.toFixed(2)}
                            </span>
                          </div>
                        )}
                        <div className="flex items-center justify-between text-base">
                          <span className="font-semibold text-gray-800">Total Due</span>
                          <span
                            className={`text-lg font-bold ${
                              cartTotals.total >= 0 ? "text-green-600" : "text-red-600"
                            }`}
                          >
                            ৳{cartTotals.total.toFixed(2)}
                          </span>
                        </div>
                        {cartTotals.hasNegativeTotal && (
                          <p className="text-xs text-red-600">
                            Total cannot be negative. Adjust discounts or deposits.
                          </p>
                        )}
                      </div>

                      <div className="space-y-3">
                        <div className="space-y-2">
                          <label className="text-sm font-medium text-gray-600">
                            Customer (optional)
                          </label>
                          <select
                            value={customerId || ""}
                            onChange={event =>
                              setCustomerId(
                                event.target.value ? Number(event.target.value) : null
                              )
                            }
                            className="w-full rounded-lg border border-gray-300 px-3 py-2 focus:border-blue-500 focus:outline-none focus:ring-2 focus:ring-blue-200"
                          >
                            <option value="">Walk-in</option>
                            {customers.map(customer => (
                              <option key={customer.id} value={customer.id}>
                                {customer.display_name}
                              </option>
                            ))}
                          </select>
                        </div>

                        <div className="space-y-2">
                          <label className="text-sm font-medium text-gray-600">
                            Payment method
                          </label>
                          <select
                            value={paymentMethod}
                            onChange={event => setPaymentMethod(event.target.value)}
                            className="w-full rounded-lg border border-gray-300 px-3 py-2 focus:border-blue-500 focus:outline-none focus:ring-2 focus:ring-blue-200"
                          >
                            <option value="CASH">Cash</option>
                            <option value="CARD">Card</option>
                            <option value="TRANSFER">Bank Transfer</option>
                            <option value="MOBILE_MONEY">Mobile Money</option>
                          </select>
                        </div>

                        <button
                          type="button"
                          onClick={handleGeneralSale}
                          disabled={
                            !cartEntries.length ||
                            cartTotals.hasNegativeTotal ||
                            cartTotals.total <= 0
                          }
                          className="inline-flex w-full items-center justify-center gap-2 rounded-lg bg-green-600 px-4 py-2 text-sm font-semibold text-white shadow-lg hover:bg-green-700 disabled:cursor-not-allowed disabled:bg-gray-300"
                        >
                          <ShoppingCart className="h-4 w-4" />
                          Complete Sale
                        </button>
                      </div>
                    </div>
                  )}
                </div>
              </section>
            </div>
          )}
        </main>
      </div>

      <Modal
        isOpen={showInvoicePreview && !!selectedNozzle && quantityNumber > 0}
        onClose={() => setShowInvoicePreview(false)}
        title="Fuel Invoice Preview"
        size="lg"
      >
        {selectedNozzle ? (
          <div className="space-y-6">
            <div className="text-center">
              <h3 className="text-xl font-semibold text-gray-900">
                {company?.company_name || "Adib Filling Station"}
              </h3>
              <div className="mt-1 text-sm text-gray-500">
                <p>{company?.address || "Mouchak-Fulbaria Road, Dhaka"}</p>
              </div>
              <div className="mt-3 text-sm text-gray-600">
                {customerId ? (
                  <p>
                    Customer:{" "}
                    {customers.find(customer => customer.id === customerId)?.display_name ||
                      customerId}
                  </p>
                ) : (
                  <p>Customer: Walk-in Customer</p>
                )}
                <p>Payment Method: {paymentMethod || "CASH"}</p>
                {vehiclePlate ? <p>Vehicle Plate: {vehiclePlate.toUpperCase()}</p> : null}
              </div>
            </div>

            <div className="rounded-lg border border-gray-200">
              <div className="grid grid-cols-2 gap-4 border-b border-gray-200 bg-gray-50 p-4 text-sm text-gray-600">
                <div>
                  <p className="font-medium text-gray-500 uppercase tracking-wide text-xs">
                    Invoice
                  </p>
                  <p>
                    INV-{(selectedNozzle?.nozzle_number || "0000")
                      .replace(/[^0-9]/g, "")
                      .padStart(6, "0")}
                  </p>
                </div>
                <div className="text-right">
                  <p className="font-medium text-gray-500 uppercase tracking-wide text-xs">
                    Nozzle
                  </p>
                  <p>{selectedNozzle.nozzle_number}</p>
                </div>
              </div>

              <div className="p-4">
                <table className="w-full text-sm text-gray-700">
                  <thead>
                    <tr className="text-left text-xs uppercase tracking-wide text-gray-500">
                      <th className="pb-2">Item</th>
                      <th className="pb-2 text-right">Quantity</th>
                      <th className="pb-2 text-right">Unit Price</th>
                      <th className="pb-2 text-right">Amount</th>
                    </tr>
                  </thead>
                  <tbody>
                    <tr className="border-t border-gray-200">
                      <td className="py-3">
                        <p className="font-medium text-gray-900">
                          {selectedNozzle.product_name}
                        </p>
                      </td>
                      <td className="py-3 text-right">
                        {quantityNumber.toFixed(2)} {selectedUnit}
                      </td>
                      <td className="py-3 text-right">
                        ৳{Number(unitPrice).toFixed(2)}
                      </td>
                      <td className="py-3 text-right font-semibold text-gray-900">
                        ৳{Number(amountNumber || 0).toFixed(2)}
                      </td>
                    </tr>
                  </tbody>
                </table>
              </div>

              <div className="flex items-center justify-end gap-12 border-t border-gray-200 bg-gray-50 p-4 text-sm">
                <div className="space-y-1 text-right">
                  <div className="flex items-center justify-between gap-6">
                    <span className="text-gray-600">Subtotal</span>
                    <span className="font-medium">
                      ৳{Number(amountNumber || 0).toFixed(2)}
                    </span>
                  </div>
                  <div className="flex items-center justify-between gap-6">
                    <span className="text-gray-600">Tax</span>
                    <span className="font-medium">৳0.00</span>
                  </div>
                  <div className="flex items-center justify-between gap-6 text-base font-semibold text-gray-900">
                    <span>Total Due</span>
                    <span>৳{Number(amountNumber || 0).toFixed(2)}</span>
                  </div>
                </div>
              </div>
            </div>

            <div className="text-xs text-gray-500">
              <p>
                Date/Time:{" "}
                {new Date().toLocaleString(undefined, {
                  dateStyle: "medium",
                  timeStyle: "short",
                })}
              </p>
            </div>
          </div>
        ) : null}
      </Modal>
    </div>
  )
}


