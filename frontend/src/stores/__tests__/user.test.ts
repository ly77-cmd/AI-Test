import { describe, it, expect, vi, beforeEach, afterEach } from 'vitest'
import { setActivePinia, createPinia } from 'pinia'
import { useUserStore } from '@/stores/user'

vi.mock('@/api/index', () => ({
  default: {
    post: vi.fn(),
    get: vi.fn(),
    put: vi.fn(),
  },
}))

vi.mock('@/router', () => ({
  default: {
    push: vi.fn(),
  },
}))

describe('User Store', () => {
  let userStore: ReturnType<typeof useUserStore>

  beforeEach(() => {
    setActivePinia(createPinia())
    userStore = useUserStore()
    localStorage.clear()
  })

  afterEach(() => {
    vi.clearAllMocks()
    localStorage.clear()
  })

  describe('Initial State', () => {
    it('should initialize with empty token and null userInfo', () => {
      expect(userStore.token).toBe('')
      expect(userStore.userInfo).toBeNull()
    })

    it('should load token from localStorage on init', () => {
      localStorage.setItem('token', 'persisted-token')
      const store = useUserStore()
      expect(store.token).toBe('persisted-token')
    })
  })

  describe('Getters', () => {
    describe('isLoggedIn', () => {
      it('should return false when token is empty', () => {
        expect(userStore.isLoggedIn).toBe(false)
      })

      it('should return true when token exists', () => {
        userStore.setToken('valid-token')
        expect(userStore.isLoggedIn).toBe(true)
      })
    })

    describe('isAdmin', () => {
      it('should return false when userInfo is null', () => {
        expect(userStore.isAdmin).toBe(false)
      })

      it('should return true when role is admin', () => {
        userStore.userInfo = {
          id: 1,
          username: 'admin',
          email: 'admin@test.com',
          fullName: 'Admin User',
          role: 'admin',
          isActive: true,
          createdAt: '2024-01-01T00:00:00Z',
        }
        expect(userStore.isAdmin).toBe(true)
      })

      it('should return false when role is user', () => {
        userStore.userInfo = {
          id: 2,
          username: 'normaluser',
          email: 'user@test.com',
          fullName: 'Normal User',
          role: 'user',
          isActive: true,
          createdAt: '2024-01-01T00:00:00Z',
        }
        expect(userStore.isAdmin).toBe(false)
      })

      it('should return false when role is viewer', () => {
        userStore.userInfo = {
          id: 3,
          username: 'viewer',
          email: 'viewer@test.com',
          fullName: 'Viewer',
          role: 'viewer',
          isActive: true,
          createdAt: '2024-01-01T00:00:00Z',
        }
        expect(userStore.isAdmin).toBe(false)
      })
    })
  })

  describe('Actions', () => {
    let mockService: any

    beforeEach(async () => {
      mockService = await import('@/api/index')
    })

    describe('login', () => {
      it('should login successfully and set token', async () => {
        const mockToken = 'jwt-access-token-xyz'
        ;(mockService.default.post as any).mockResolvedValue({
          access_token: mockToken,
          token_type: 'bearer',
          expires_in: 1800,
        })
        ;(mockService.default.get as any).mockResolvedValue({
          id: 1,
          username: 'testuser',
          email: 'test@test.com',
          full_name: 'Test User',
          role: 'user',
          is_active: true,
          created_at: '2024-01-01T00:00:00Z',
        })

        const result = await userStore.login({ username: 'testuser', password: 'Testpass123' })

        expect(result.success).toBe(true)
        expect(userStore.token).toBe(mockToken)
        expect(localStorage.getItem('token')).toBe(mockToken)
        expect(mockService.default.post).toHaveBeenCalledWith('/v1/auth/login', {
          username: 'testuser',
          password: 'Testpass123',
        })
      })

      it('should handle login failure with wrong credentials', async () => {
        const error = new Error('Request failed') as Error & { response?: { status: number; data: { detail: string } } }
        error.response = {
          status: 401,
          data: { detail: 'Invalid username or password' },
        }
        ;(mockService.default.post as any).mockRejectedValue(error)

        const result = await userStore.login({ username: 'wrong', password: 'wrong' })

        expect(result.success).toBe(false)
        expect(result.message).toContain('Invalid')
        expect(userStore.token).toBe('')
      })

      it('should handle network error during login', async () => {
        ;(mockService.default.post as any).mockRejectedValue(new Error('Network error'))

        const result = await userStore.login({ username: 'user', password: 'pass' })

        expect(result.success).toBe(false)
      })

      it('should handle missing access_token in response', async () => {
        ;(mockService.default.post as any).mockResolvedValue({})

        const result = await userStore.login({ username: 'user', password: 'pass' })

        expect(result.success).toBe(false)
        expect(result.message).toContain('Login failed')
      })
    })

    describe('register', () => {
      it('should register successfully', async () => {
        ;(mockService.default.post as any).mockResolvedValue({
          id: 1,
          username: 'newuser',
          email: 'new@test.com',
          full_name: 'New User',
          role: 'user',
          is_active: true,
          created_at: '2024-01-01T00:00:00Z',
        })

        const result = await userStore.register({
          username: 'newuser',
          email: 'new@test.com',
          password: 'Newpass123',
          confirmPassword: 'Newpass123',
          fullName: 'New User',
        })

        expect(result.success).toBe(true)
        expect(mockService.default.post).toHaveBeenCalledWith('/v1/auth/register', {
          username: 'newuser',
          email: 'new@test.com',
          password: 'Newpass123',
          full_name: 'New User',
        })
      })

      it('should handle registration failure with duplicate username', async () => {
        const error = new Error() as Error & { response?: { status: number; data: { detail: string } } }
        error.response = {
          status: 400,
          data: { detail: 'Username already registered' },
        }
        ;(mockService.default.post as any).mockRejectedValue(error)

        const result = await userStore.register({
          username: 'existing',
          email: 'existing@test.com',
          password: 'Pass123',
          confirmPassword: 'Pass123',
          fullName: '',
        })

        expect(result.success).toBe(false)
        expect(result.message).toContain('Username already registered')
      })
    })

    describe('getUserInfo', () => {
      it('should fetch and set user info', async () => {
        userStore.setToken('test-token')
        const mockUserInfo = {
          id: 1,
          username: 'testuser',
          email: 'test@test.com',
          full_name: 'Test User',
          role: 'admin',
          is_active: true,
          created_at: '2024-01-01T00:00:00Z',
        }
        ;(mockService.default.get as any).mockResolvedValue(mockUserInfo)

        const result = await userStore.getUserInfo()

        expect(result).toEqual({
          id: 1,
          username: 'testuser',
          email: 'test@test.com',
          fullName: 'Test User',
          role: 'admin',
          isActive: true,
          createdAt: '2024-01-01T00:00:00Z',
        })
        expect(userStore.userInfo?.role).toBe('admin')
      })

      it('should clear auth on getUserInfo failure', async () => {
        userStore.setToken('invalid-token')
        ;(mockService.default.get as any).mockRejectedValue(new Error('Unauthorized'))

        try {
          await userStore.getUserInfo()
        } catch (_e) {
          // expected
        }

        expect(userStore.token).toBe('')
        expect(userStore.userInfo).toBeNull()
      })
    })

    describe('updateUserInfo', () => {
      it('should update user info successfully', async () => {
        userStore.userInfo = {
          id: 1,
          username: 'testuser',
          email: 'old@test.com',
          fullName: 'Old Name',
          role: 'user',
          isActive: true,
          createdAt: '2024-01-01T00:00:00Z',
        }

        ;(mockService.default.put as any).mockResolvedValue({
          id: 1,
          username: 'testuser',
          email: 'updated@test.com',
          full_name: 'Updated Name',
          role: 'user',
          is_active: true,
          created_at: '2024-01-01T00:00:00Z',
        })

        const result = await userStore.updateUserInfo({
          email: 'updated@test.com',
          fullName: 'Updated Name',
        })

        expect(result.success).toBe(true)
        expect(userStore.userInfo?.email).toBe('updated@test.com')
        expect(userStore.userInfo?.fullName).toBe('Updated Name')
      })
    })

    describe('logout', () => {
      it('should clear token and userInfo on logout', async () => {
        userStore.setToken('some-token')
        userStore.userInfo = {
          id: 1,
          username: 'user',
          email: 'user@test.com',
          fullName: 'User',
          role: 'user',
          isActive: true,
          createdAt: '2024-01-01T00:00:00Z',
        }
        localStorage.setItem('token', 'some-token')

        ;(mockService.default.post as any).mockResolvedValue({})
        const routerMock = await import('@/router')

        await userStore.logout()

        expect(userStore.token).toBe('')
        expect(userStore.userInfo).toBeNull()
        expect(localStorage.getItem('token')).toBeNull()
        expect(routerMock.default.push).toHaveBeenCalledWith('/login')
      })

      it('should clear state even if logout API fails', async () => {
        userStore.setToken('some-token')
        ;(mockService.default.post as any).mockRejectedValue(new Error('Network error'))

        await userStore.logout()

        expect(userStore.token).toBe('')
        expect(userStore.userInfo).toBeNull()
      })
    })

    describe('clearAuth', () => {
      it('should clear all auth state', () => {
        userStore.setToken('token-to-clear')
        userStore.userInfo = {
          id: 1,
          username: 'user',
          email: 'user@test.com',
          fullName: 'User',
          role: 'user',
          isActive: true,
          createdAt: '2024-01-01T00:00:00Z',
        }

        userStore.clearAuth()

        expect(userStore.token).toBe('')
        expect(userStore.userInfo).toBeNull()
        expect(localStorage.getItem('token')).toBeNull()
      })
    })

    describe('checkAuth', () => {
      it('should return false when no token', () => {
        expect(userStore.checkAuth()).toBe(false)
      })

      it('should return true when token exists', () => {
        userStore.setToken('valid-token')
        expect(userStore.checkAuth()).toBe(true)
      })
    })
  })
})
