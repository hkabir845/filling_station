/**
 * Reusable API Hooks
 */

import { useState, useEffect } from 'react'
import api from '@/lib/api'

interface UseApiOptions<T> {
  initialData?: T
  autoFetch?: boolean
}

export function useApi<T>(url: string, options: UseApiOptions<T> = {}) {
  const { initialData = null, autoFetch = true } = options
  
  const [data, setData] = useState<T | null>(initialData)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const fetchData = async () => {
    setLoading(true)
    setError(null)
    try {
      const response = await api.get(url)
      setData(response.data)
      return response.data
    } catch (err: any) {
      const errorMessage = err.response?.data?.detail || 'An error occurred'
      setError(errorMessage)
      throw new Error(errorMessage)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    if (autoFetch) {
      fetchData()
    }
  }, [url])

  const refetch = () => fetchData()

  return { data, loading, error, refetch }
}

export function useApiMutation<TData = any, TVariables = any>() {
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const mutate = async (
    method: 'post' | 'put' | 'patch' | 'delete',
    url: string,
    data?: TVariables
  ): Promise<TData> => {
    setLoading(true)
    setError(null)
    try {
      const response = await api[method](url, data)
      return response.data
    } catch (err: any) {
      const errorMessage = err.response?.data?.detail || 'An error occurred'
      setError(errorMessage)
      throw new Error(errorMessage)
    } finally {
      setLoading(false)
    }
  }

  const post = (url: string, data?: TVariables) => mutate('post', url, data)
  const put = (url: string, data?: TVariables) => mutate('put', url, data)
  const patch = (url: string, data?: TVariables) => mutate('patch', url, data)
  const del = (url: string) => mutate('delete', url)

  return { post, put, patch, delete: del, loading, error }
}

















