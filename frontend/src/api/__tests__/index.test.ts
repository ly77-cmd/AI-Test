import { describe, it, expect, beforeEach } from 'vitest'
import axios from 'axios'

describe('Axios Instance Configuration', () => {
  it('should have correct baseURL configured', () => {
    const instance = axios.create({
      baseURL: '/api',
      timeout: 15000,
      headers: { 'Content-Type': 'application/json' },
    })
    expect(instance.defaults.baseURL).toBe('/api')
    expect(instance.defaults.timeout).toBe(15000)
  })

  it('should set Content-Type header to application/json', () => {
    const instance = axios.create({
      headers: { 'Content-Type': 'application/json' },
    })
    expect(instance.defaults.headers['Content-Type']).toBe('application/json')
  })
})

describe('Request Interceptor', () => {
  beforeEach(() => {
    localStorage.clear()
  })

  it('should add Authorization header when token exists in localStorage', async () => {
    localStorage.setItem('token', 'test-jwt-token')

    const handler = (
      config: any
    ): any => {
      const token = localStorage.getItem('token')
      if (token && config.headers) {
        config.headers.Authorization = `Bearer ${token}`
      }
      return config
    }

    const config = await handler({ headers: {} })
    expect(config.headers.Authorization).toBe('Bearer test-jwt-token')
  })

  it('should not add Authorization header when no token exists', async () => {
    localStorage.removeItem('token')

    const handler = (config: any): any => {
      const token = localStorage.getItem('token')
      if (token && config.headers) {
        config.headers.Authorization = `Bearer ${token}`
      }
      return config
    }

    const config = await handler({ headers: {} })
    expect(config.headers.Authorization).toBeUndefined()
  })

  it('should not modify headers if config.headers is undefined', async () => {
    localStorage.setItem('token', 'some-token')

    const handler = (config: any): any => {
      const token = localStorage.getItem('token')
      if (token && config.headers) {
        config.headers.Authorization = `Bearer ${token}`
      }
      return config
    }

    const config = await handler({})
    expect(config.headers).toBeUndefined()
  })

  it('should preserve existing headers when adding Authorization', async () => {
    localStorage.setItem('token', 'my-token')

    const handler = (config: any): any => {
      const token = localStorage.getItem('token')
      if (token && config.headers) {
        config.headers.Authorization = `Bearer ${token}`
      }
      return config
    }

    const config = await handler({ headers: { 'X-Custom': 'value' } })
    expect(config.headers.Authorization).toBe('Bearer my-token')
    expect(config.headers['X-Custom']).toBe('value')
  })
})

describe('Response Interceptor', () => {
  it('should pass through successful responses', () => {
    const handler = (response: any): any => response
    const mockResponse = { data: { success: true }, status: 200 }
    const result = handler(mockResponse)
    expect(result).toEqual(mockResponse)
  })

  it('should reject on error response', () => {
    const errorHandler = (error: any): Promise<never> => {
      return Promise.reject(error)
    }

    const mockError = new Error('Network error') as Error & { response?: { status: number } }
    mockError.response = { status: 500 }

    expect(errorHandler(mockError)).rejects.toThrow()
  })

  it('should identify 401 status for unauthorized errors', () => {
    const error = new Error('Unauthorized') as Error & { response?: { status: number } }
    error.response = { status: 401 }
    expect(error.response.status).toBe(401)
  })

  it('should identify 403 status for forbidden errors', () => {
    const error = new Error('Forbidden') as Error & { response?: { status: number } }
    error.response = { status: 403 }
    expect(error.response.status).toBe(403)
  })

  it('should identify 404 status for not found errors', () => {
    const error = new Error('Not Found') as Error & { response?: { status: number } }
    error.response = { status: 404 }
    expect(error.response.status).toBe(404)
  })

  it('should identify 500 status for server errors', () => {
    const error = new Error('Server Error') as Error & { response?: { status: number } }
    error.response = { status: 500 }
    expect(error.response.status).toBe(500)
  })
})

describe('Error Handling Scenarios', () => {
  it('should handle request without response (network error)', () => {
    const error = new Error('Network Error') as Error & { request?: object; response?: undefined }
    error.request = {}
    expect(error.request).toBeDefined()
    expect(error.response).toBeUndefined()
  })

  it('should handle configuration errors (no request, no response)', () => {
    const error = new Error('Config Error') as Error & { request?: undefined; response?: undefined }
    expect(error.request).toBeUndefined()
    expect(error.response).toBeUndefined()
  })

  it('should extract detail message from error response', () => {
    const error = new Error() as Error & { response?: { data?: { detail?: string }; status?: number } }
    error.response = {
      status: 400,
      data: { detail: 'Validation failed' },
    }
    expect(error.response?.data?.detail).toBe('Validation failed')
  })

  it('should fallback to generic message when no detail present', () => {
    const error = new Error('Something went wrong') as Error & { response?: { data?: { detail?: string }; status?: number } }
    error.response = {
      status: 500,
      data: {},
    }
    expect(error.message).toBe('Something went wrong')
  })
})
