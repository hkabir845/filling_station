'use client'

import { useState, useEffect } from 'react'
import { useRouter } from 'next/navigation'

export default function LoginPage() {
  const router = useRouter()
  const [username, setUsername] = useState('')
  const [password, setPassword] = useState('')
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)
  const [backendConnected, setBackendConnected] = useState<boolean | null>(null)

  // Test backend connection on component mount
  useEffect(() => {
    let mounted = true
    
    const testConnection = async () => {
      if (!mounted) return
      
      try {
        // Test health endpoint directly - use no-cors mode first to check if server is up
        const healthUrl = 'http://localhost:8000/health'
        
        // First try with CORS
        try {
          const response = await fetch(healthUrl, {
            method: 'GET',
            mode: 'cors',
            cache: 'no-cache',
            headers: {
              'Accept': 'application/json',
            },
          })
          
          if (response.ok) {
            const data = await response.json()
            if (mounted) {
              setBackendConnected(true)
              setError('') // Clear any previous errors
            }
            return
          }
        } catch (corsError) {
          // If CORS fails, try without CORS mode (might be a CORS issue)
          console.warn('CORS request failed, trying alternative method:', corsError)
        }
        
        // Alternative: Try using the API base URL
        try {
          const baseUrl = process.env.NEXT_PUBLIC_API_BASE_URL || 'http://localhost:8000/api'
          const apiHealthUrl = baseUrl.replace('/api', '') + '/health'
          const response = await fetch(apiHealthUrl, {
            method: 'GET',
            mode: 'cors',
            cache: 'no-cache',
          })
          
          if (response.ok) {
            if (mounted) {
              setBackendConnected(true)
              setError('')
            }
            return
          }
        } catch (altError) {
          console.warn('Alternative connection test failed:', altError)
        }
        
        // If both fail, backend is not reachable
        if (mounted) {
          setBackendConnected(false)
          setError('Cannot connect to backend server. Please ensure the backend is running on http://localhost:8000')
        }
      } catch (err: any) {
        console.error('Connection test error:', err)
        if (mounted) {
          setBackendConnected(false)
          if (err.message && (err.message.includes('fetch') || err.message.includes('Failed to fetch'))) {
            setError('Cannot connect to backend server. Please ensure the backend is running on http://localhost:8000')
          }
        }
      }
    }
    
    // Test connection immediately
    testConnection()
    
    // Also test periodically in case backend starts later
    const interval = setInterval(() => {
      if (mounted && backendConnected !== true) {
        testConnection()
      }
    }, 3000) // Check every 3 seconds if not connected
    
    return () => {
      mounted = false
      clearInterval(interval)
    }
  }, [backendConnected])

  const handleLogin = async (e: React.FormEvent) => {
    e.preventDefault()
    setError('')
    setLoading(true)

    try {
      const baseUrl = process.env.NEXT_PUBLIC_API_BASE_URL || 'http://localhost:8000/api'
      const loginUrl = `${baseUrl}/auth/login`
      
      // Send as URL-encoded form data (OAuth2PasswordRequestForm format)
      const params = new URLSearchParams()
      params.append('username', username.trim())
      params.append('password', password)
      
      console.log('Attempting login to:', loginUrl)
      console.log('Username:', username.trim())
      
      // Use fetch directly for login to avoid axios header conflicts
      const response = await fetch(loginUrl, {
        method: 'POST',
        mode: 'cors',
        cache: 'no-cache',
        credentials: 'omit',  // Don't include credentials (we use JWT tokens, not cookies)
        headers: {
          'Content-Type': 'application/x-www-form-urlencoded',
          'Accept': 'application/json',
        },
        body: params.toString()
      })

      if (!response.ok) {
        let errorMessage = 'Login failed'
        try {
          const errorData = await response.json()
          errorMessage = errorData.detail || errorMessage
        } catch {
          // If response is not JSON, use status text
          errorMessage = response.statusText || `Server error (${response.status})`
        }
        throw new Error(errorMessage)
      }

      const data = await response.json()
      const { access_token, refresh_token, user } = data

      if (!access_token) {
        throw new Error('No access token received from server')
      }

      // Store tokens and user info
      localStorage.setItem('access_token', access_token)
      localStorage.setItem('refresh_token', refresh_token || '')
      localStorage.setItem('user', JSON.stringify(user))

      // Redirect based on user role
      // Cashiers go directly to POS, others go to dashboard
      if (user?.role?.toLowerCase() === 'cashier') {
        router.push('/cashier')
      } else {
        router.push('/dashboard')
      }
    } catch (err: any) {
      console.error('Login error:', err)
      let errorMessage = 'Login failed. Please check your credentials.'
      
      // Check if it's a network/connection error
      if (err instanceof TypeError && (err.message.includes('fetch') || err.message.includes('Failed to fetch'))) {
        errorMessage = 'Cannot connect to server. Please ensure the backend is running on http://localhost:8000'
        setBackendConnected(false)
      } else if (err.message) {
        errorMessage = err.message
      }
      
      setError(errorMessage)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="min-h-screen flex items-center justify-center bg-gradient-to-br from-blue-50 to-indigo-100">
      <div className="max-w-md w-full bg-white rounded-lg shadow-xl p-8">
        <div className="text-center mb-8">
          <h1 className="text-3xl font-bold text-gray-900">Filling Station ERP</h1>
          <p className="text-gray-600 mt-2">QuickBooks Style Business Management</p>
        </div>

        <form onSubmit={handleLogin} className="space-y-6">
          {backendConnected === false && (
            <div className="bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded">
              <p className="font-semibold">⚠️ Cannot connect to backend server</p>
              <p className="text-sm mt-1">Please ensure the backend is running on http://localhost:8000</p>
              <p className="text-xs mt-2 text-red-600">
                💡 Tip: Run <code className="bg-red-100 px-1 rounded">python -m uvicorn app.main:app --reload</code> in the backend directory
              </p>
            </div>
          )}
          {backendConnected === true && error && (
            <div className="bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded">
              {error}
            </div>
          )}
          {backendConnected === null && (
            <div className="bg-blue-50 border border-blue-200 text-blue-700 px-4 py-3 rounded flex items-center">
              <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-blue-600 mr-2"></div>
              <span>Checking backend connection...</span>
            </div>
          )}
          {backendConnected === true && !error && (
            <div className="bg-green-50 border border-green-200 text-green-700 px-4 py-3 rounded text-sm">
              ✅ Backend connected successfully
            </div>
          )}

          <div>
            <label htmlFor="username" className="block text-sm font-medium text-gray-700 mb-2">
              Username
            </label>
            <input
              id="username"
              type="text"
              value={username}
              onChange={(e) => setUsername(e.target.value)}
              className="w-full px-4 py-2 border border-gray-300 rounded-md focus:ring-2 focus:ring-blue-500 focus:border-transparent"
              placeholder="Enter your username"
              required
            />
          </div>

          <div>
            <label htmlFor="password" className="block text-sm font-medium text-gray-700 mb-2">
              Password
            </label>
            <input
              id="password"
              type="password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              className="w-full px-4 py-2 border border-gray-300 rounded-md focus:ring-2 focus:ring-blue-500 focus:border-transparent"
              placeholder="Enter your password"
              required
            />
          </div>

          <button
            type="submit"
            disabled={loading}
            className="w-full bg-blue-600 text-white py-2 px-4 rounded-md hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:ring-offset-2 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
          >
            {loading ? 'Logging in...' : 'Login'}
          </button>
        </form>

        <div className="mt-6 text-center text-sm text-gray-600">
          <p>Demo Credentials:</p>
          <p className="font-mono mt-1">Admin: admin / admin123</p>
          <p className="font-mono">Accountant: accountant / acc123</p>
          <p className="font-mono">Cashier: cashier1 / cash123</p>
        </div>
      </div>
    </div>
  )
}




