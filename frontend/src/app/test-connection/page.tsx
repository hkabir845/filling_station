'use client'

import { useState, useEffect } from 'react'

export default function TestConnectionPage() {
  const [results, setResults] = useState<any>({})
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    const testConnection = async () => {
      const testResults: any = {}

      // Test 1: Health endpoint
      try {
        const healthResponse = await fetch('http://localhost:8000/health', {
          method: 'GET',
          mode: 'cors',
        })
        testResults.health = {
          status: healthResponse.status,
          ok: healthResponse.ok,
          data: await healthResponse.json(),
        }
      } catch (err: any) {
        testResults.health = {
          error: err.message,
          ok: false,
        }
      }

      // Test 2: Login endpoint (OPTIONS)
      try {
        const optionsResponse = await fetch('http://localhost:8000/api/auth/login', {
          method: 'OPTIONS',
          mode: 'cors',
          headers: {
            'Origin': 'http://localhost:3000',
            'Access-Control-Request-Method': 'POST',
          },
        })
        testResults.cors = {
          status: optionsResponse.status,
          ok: optionsResponse.ok,
          headers: Object.fromEntries(
            Array.from(optionsResponse.headers.entries()).filter(([key]) =>
              key.toLowerCase().includes('access-control')
            )
          ),
        }
      } catch (err: any) {
        testResults.cors = {
          error: err.message,
          ok: false,
        }
      }

      // Test 3: Login endpoint (POST)
      try {
        const params = new URLSearchParams()
        params.append('username', 'admin')
        params.append('password', 'admin123')

        const loginResponse = await fetch('http://localhost:8000/api/auth/login', {
          method: 'POST',
          mode: 'cors',
          headers: {
            'Content-Type': 'application/x-www-form-urlencoded',
          },
          body: params.toString(),
        })
        testResults.login = {
          status: loginResponse.status,
          ok: loginResponse.ok,
          hasToken: false,
        }
        if (loginResponse.ok) {
          const data = await loginResponse.json()
          testResults.login.hasToken = !!data.access_token
          testResults.login.data = { ...data, access_token: data.access_token ? '***' : null }
        } else {
          testResults.login.error = await loginResponse.text()
        }
      } catch (err: any) {
        testResults.login = {
          error: err.message,
          ok: false,
        }
      }

      setResults(testResults)
      setLoading(false)
    }

    testConnection()
  }, [])

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600 mx-auto"></div>
          <p className="mt-4 text-gray-600">Testing connection...</p>
        </div>
      </div>
    )
  }

  return (
    <div className="min-h-screen bg-gray-50 p-8">
      <div className="max-w-4xl mx-auto">
        <h1 className="text-3xl font-bold mb-8">Backend Connection Test</h1>

        <div className="space-y-6">
          {/* Health Test */}
          <div className="bg-white rounded-lg shadow p-6">
            <h2 className="text-xl font-semibold mb-4">1. Health Endpoint</h2>
            {results.health?.ok ? (
              <div className="text-green-600">
                <p>✅ Status: {results.health.status}</p>
                <pre className="mt-2 bg-gray-100 p-4 rounded">
                  {JSON.stringify(results.health.data, null, 2)}
                </pre>
              </div>
            ) : (
              <div className="text-red-600">
                <p>❌ Failed</p>
                <p className="text-sm mt-2">{results.health?.error}</p>
              </div>
            )}
          </div>

          {/* CORS Test */}
          <div className="bg-white rounded-lg shadow p-6">
            <h2 className="text-xl font-semibold mb-4">2. CORS Preflight (OPTIONS)</h2>
            {results.cors?.ok ? (
              <div className="text-green-600">
                <p>✅ Status: {results.cors.status}</p>
                <pre className="mt-2 bg-gray-100 p-4 rounded">
                  {JSON.stringify(results.cors.headers, null, 2)}
                </pre>
              </div>
            ) : (
              <div className="text-red-600">
                <p>❌ Failed</p>
                <p className="text-sm mt-2">{results.cors?.error}</p>
              </div>
            )}
          </div>

          {/* Login Test */}
          <div className="bg-white rounded-lg shadow p-6">
            <h2 className="text-xl font-semibold mb-4">3. Login Endpoint (POST)</h2>
            {results.login?.ok ? (
              <div className="text-green-600">
                <p>✅ Status: {results.login.status}</p>
                <p>✅ Token Received: {results.login.hasToken ? 'Yes' : 'No'}</p>
                <pre className="mt-2 bg-gray-100 p-4 rounded">
                  {JSON.stringify(results.login.data, null, 2)}
                </pre>
              </div>
            ) : (
              <div className="text-red-600">
                <p>❌ Failed</p>
                <p className="text-sm mt-2">{results.login?.error}</p>
              </div>
            )}
          </div>

          {/* Summary */}
          <div className="bg-white rounded-lg shadow p-6">
            <h2 className="text-xl font-semibold mb-4">Summary</h2>
            {results.health?.ok && results.cors?.ok && results.login?.ok ? (
              <div className="text-green-600 text-lg">
                ✅ All tests passed! Backend is accessible from frontend.
              </div>
            ) : (
              <div className="text-red-600 text-lg">
                ❌ Some tests failed. Check the details above.
              </div>
            )}
          </div>

          <div className="bg-blue-50 border border-blue-200 rounded-lg p-4">
            <p className="text-sm text-blue-800">
              <strong>Note:</strong> If all tests pass here but login page still shows error,
              try clearing browser cache or using incognito mode.
            </p>
          </div>
        </div>
      </div>
    </div>
  )
}


