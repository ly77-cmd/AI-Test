import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import service from '@/api/index'
import router from '@/router'

export interface UserInfo {
  id: number
  username: string
  email: string
  fullName: string
  role: 'admin' | 'user' | 'viewer'
  isActive: boolean
  createdAt: string
}

export interface LoginForm {
  username: string
  password: string
}

export interface RegisterForm {
  username: string
  email: string
  password: string
  confirmPassword: string
  fullName: string
}

export const useUserStore = defineStore('user', () => {
  const _token = ref<string>(localStorage.getItem('token') || '')
  const userInfo = ref<UserInfo | null>(null)

  const token = computed({
    get: () => _token.value || localStorage.getItem('token') || '',
    set: (val: string) => { _token.value = val }
  })

  const isLoggedIn = computed(() => !!token.value)
  const isAdmin = computed(() => userInfo.value?.role === 'admin')

  function setToken(newToken: string) {
    token.value = newToken
    localStorage.setItem('token', newToken)
  }

  function clearAuth() {
    token.value = ''
    userInfo.value = null
    localStorage.removeItem('token')
  }

  async function login(loginForm: LoginForm) {
    try {
      const res: any = await service.post('/v1/auth/login', loginForm)
      if (res.access_token) {
        setToken(res.access_token)
        await getUserInfo()
        return { success: true }
      }
      return { success: false, message: 'Login failed' }
    } catch (error: any) {
      const message = error.response?.data?.detail || 'Login failed'
      return { success: false, message }
    }
  }

  async function register(registerForm: RegisterForm) {
    try {
      await service.post('/v1/auth/register', {
        username: registerForm.username,
        email: registerForm.email,
        password: registerForm.password,
        full_name: registerForm.fullName,
      })
      return { success: true }
    } catch (error: any) {
      const message = error.response?.data?.detail || 'Registration failed'
      return { success: false, message }
    }
  }

  async function getUserInfo() {
    try {
      const res: any = await service.get('/v1/auth/me')
      userInfo.value = {
        id: res.id,
        username: res.username,
        email: res.email,
        fullName: res.full_name || '',
        role: res.role,
        isActive: res.is_active,
        createdAt: res.created_at,
      }
      return userInfo.value
    } catch (error) {
      clearAuth()
      throw error
    }
  }

  async function updateUserInfo(updateData: Partial<UserInfo>) {
    try {
      const res: any = await service.put('/v1/auth/me', {
        email: updateData.email,
        full_name: updateData.fullName,
      })
      if (userInfo.value) {
        userInfo.value.email = res.email
        userInfo.value.fullName = res.full_name
      }
      return { success: true }
    } catch (error: any) {
      const message = error.response?.data?.detail || 'Update failed'
      return { success: false, message }
    }
  }

  async function logout() {
    try {
      await service.post('/v1/auth/logout')
    } catch (error) {
      console.warn('Logout API call failed:', error)
    } finally {
      clearAuth()
      router.push('/login')
    }
  }

  function checkAuth() {
    if (!token.value) {
      return false
    }
    return true
  }

  return {
    token,
    userInfo,
    isLoggedIn,
    isAdmin,
    setToken,
    clearAuth,
    login,
    register,
    getUserInfo,
    updateUserInfo,
    logout,
    checkAuth,
  }
})
