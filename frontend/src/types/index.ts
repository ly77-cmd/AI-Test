export interface ApiResponse<T = any> {
  code: number
  message: string
  data: T
}

export interface PaginatedData<T = any> {
  items: T[]
  total: number
  page: number
  pageSize: number
}

export interface TestCase {
  id: string
  name: string
  description?: string
  status: 'active' | 'inactive' | 'draft'
  priority: 'low' | 'medium' | 'high' | 'critical'
  createdAt: string
  updatedAt: string
}

export interface TestTemplate {
  id: string
  name: string
  description?: string
  content: string
  createdAt: string
  updatedAt: string
}

export interface TestPlan {
  id: string
  name: string
  description?: string
  status: 'planning' | 'executing' | 'completed' | 'cancelled'
  startDate?: string
  endDate?: string
  createdAt: string
  updatedAt: string
}

export interface User {
  id: string
  username: string
  email: string
  avatar?: string
  role: 'admin' | 'user' | 'viewer'
}
