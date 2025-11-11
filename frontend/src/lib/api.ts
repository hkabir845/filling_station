/**
 * API client for making HTTP requests to the backend
 */
import axios from 'axios'
import { getTenantFromHost } from './tenant'

const API_BASE_URL = process.env.NEXT_PUBLIC_API_BASE_URL || 'http://localhost:8000/api'

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
})

// Request interceptor to add auth token, tenant subdomain, and ensure trailing slashes for list endpoints
api.interceptors.request.use(
  (config) => {
    // Only access localStorage on the client side
    if (typeof window !== 'undefined') {
      const token = localStorage.getItem('access_token')
      if (token) {
        config.headers.Authorization = `Bearer ${token}`
      }
      
      // Add tenant subdomain header if available
      const subdomain = getTenantFromHost()
      if (subdomain) {
        config.headers['X-Tenant-Subdomain'] = subdomain
      }
    }
    
    // Add trailing slash to list endpoints if not present and no path params
    if (config.url && !config.url.includes('?') && !config.url.match(/\/\d+$/) && !config.url.endsWith('/')) {
      // Only add trailing slash if it's a GET request to a list endpoint
      if (config.method === 'get' && !config.url.includes('.')) {
        config.url = config.url + '/'
      }
    }
    
    return config
  },
  (error) => {
    return Promise.reject(error)
  }
)

// Response interceptor to handle token refresh
api.interceptors.response.use(
  (response) => response,
  async (error) => {
    const originalRequest = error.config

    // If 401 and we have a refresh token, try to refresh
    if (error.response?.status === 401 && !originalRequest._retry) {
      originalRequest._retry = true

      if (typeof window !== 'undefined') {
        const refreshToken = localStorage.getItem('refresh_token')

        if (refreshToken) {
          try {
            const response = await axios.post(`${API_BASE_URL}/auth/refresh`, {
              refresh_token: refreshToken,
            })

            const { access_token } = response.data

            localStorage.setItem('access_token', access_token)

            originalRequest.headers.Authorization = `Bearer ${access_token}`

            return api(originalRequest)
          } catch (refreshError) {
            // Refresh failed, redirect to login
            localStorage.clear()
            if (typeof window !== 'undefined') {
              window.location.href = '/login'
            }
            return Promise.reject(refreshError)
          }
        } else {
          // No refresh token, redirect to login
          localStorage.clear()
          if (typeof window !== 'undefined') {
            window.location.href = '/login'
          }
        }
      }
    }

    return Promise.reject(error)
  }
)

export default api
