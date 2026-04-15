import { createRouter, createWebHistory } from 'vue-router'
import type { RouteRecordRaw } from 'vue-router'
import { useUserStore } from '@/stores/user'

const MainLayout = () => import('@/layouts/MainLayout.vue')

const routes: RouteRecordRaw[] = [
  {
    path: '/login',
    name: 'Login',
    component: () => import('@/views/Login/index.vue'),
    meta: { requiresAuth: false, title: '登录' },
  },
  {
    path: '/register',
    name: 'Register',
    component: () => import('@/views/Register/index.vue'),
    meta: { requiresAuth: false, title: '注册' },
  },
  {
    path: '/',
    component: MainLayout,
    redirect: '/dashboard',
    children: [
      {
        path: 'dashboard',
        name: 'Dashboard',
        component: () => import('@/views/dashboard/index.vue'),
        meta: { title: '仪表盘', icon: 'Odometer' },
      },
      {
        path: 'testcase',
        name: 'TestCase',
        component: () => import('@/views/testcase/index.vue'),
        meta: { title: '测试用例集', icon: 'Document' },
      },
      {
        path: 'testcase/editor',
        name: 'TestCaseEditor',
        component: () => import('@/views/testcase/EditorView.vue'),
        meta: { title: '测试用例编辑器', icon: 'Document' },
      },
      {
        path: 'template',
        name: 'Template',
        component: () => import('@/views/template/index.vue'),
        meta: { title: '模板管理', icon: 'SetUp' },
      },
      {
        path: 'plan',
        name: 'TestPlan',
        component: () => import('@/views/plan/index.vue'),
        meta: { title: '测试计划', icon: 'Calendar' },
      },
      {
        path: 'report',
        name: 'TestReport',
        component: () => import('@/views/report/index.vue'),
        meta: { title: '测试报告', icon: 'DataAnalysis' },
      },
      {
        path: 'ai-tool/upload',
        name: 'AiUpload',
        component: () => import('@/views/ai-tool/upload.vue'),
        meta: { title: '文档上传', icon: 'Upload' },
      },
      {
        path: 'ai-tool/knowledge',
        name: 'Knowledge',
        component: () => import('@/views/ai-tool/knowledge.vue'),
        meta: { title: '知识库', icon: 'FolderOpened' },
      },
      {
        path: 'ai-tool/generate',
        name: 'AiGenerate',
        component: () => import('@/views/ai-tool/generate.vue'),
        meta: { title: 'AI 生成', icon: 'MagicStick' },
      },
      {
        path: 'settings',
        name: 'Settings',
        component: () => import('@/views/settings/index.vue'),
        meta: { title: '设置', icon: 'Setting' },
      },
    ],
  },
]

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes,
})

const whiteList = ['/login', '/register']

router.beforeEach(async (to, _from, next) => {
  document.title = `${to.meta.title || ''} - AI 测试平台`

  const userStore = useUserStore()
  const token = localStorage.getItem('token')

  if (whiteList.includes(to.path)) {
    if (token && to.path === '/login') {
      next('/dashboard')
    } else {
      next()
    }
    return
  }

  if (!token) {
    next(`/login?redirect=${to.path}`)
    return
  }

  if (!userStore.userInfo) {
    try {
      await userStore.getUserInfo()
      next()
    } catch {
      userStore.clearAuth()
      next(`/login?redirect=${to.path}`)
    }
    return
  }

  next()
})

export default router
