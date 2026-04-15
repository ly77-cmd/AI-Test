import { ElMessage, ElNotification } from 'element-plus'

export const ErrorType = {
  NETWORK: 'NETWORK',
  AUTH: 'AUTH',
  PERMISSION: 'PERMISSION',
  VALIDATION: 'VALIDATION',
  SERVER: 'SERVER',
  UNKNOWN: 'UNKNOWN',
} as const

export type ErrorType = typeof ErrorType[keyof typeof ErrorType]

interface ErrorConfig {
  type: ErrorType
  message: string
  suggestion?: string
  duration?: number
  showNotification?: boolean
}

const errorConfigs: Record<number, ErrorConfig> = {
  400: {
    type: ErrorType.VALIDATION,
    message: '请求数据无效。',
    suggestion: '请检查表单内容后重试。',
  },
  401: {
    type: ErrorType.AUTH,
    message: '登录状态已过期，请重新登录。',
    showNotification: true,
  },
  403: {
    type: ErrorType.PERMISSION,
    message: '您没有执行该操作的权限。',
    suggestion: '如需访问权限，请联系管理员。',
  },
  404: {
    type: ErrorType.SERVER,
    message: '未找到请求的资源。',
  },
  422: {
    type: ErrorType.VALIDATION,
    message: '数据校验失败。',
  },
  429: {
    type: ErrorType.SERVER,
    message: '请求过于频繁。',
    suggestion: '请稍后再试。',
  },
  500: {
    type: ErrorType.SERVER,
    message: '服务器发生了意外错误。',
  },
  502: {
    type: ErrorType.SERVER,
    message: '上游服务暂时不可用。',
  },
  503: {
    type: ErrorType.SERVER,
    message: '服务维护中。',
  },
}

function extractErrorDetail(error: any): string {
  const data = error?.response?.data
  if (!data) {
    return ''
  }

  if (typeof data.detail === 'string' && data.detail.trim()) {
    return data.detail.trim()
  }

  if (Array.isArray(data.detail) && data.detail.length) {
    const messages = data.detail
      .map((item: any) => item?.msg || item?.message || '')
      .filter(Boolean)
    if (messages.length) {
      return messages.join('；')
    }
  }

  if (typeof data.message === 'string' && data.message.trim()) {
    return data.message.trim()
  }

  return ''
}

export function getHttpErrorMessage(error: any): string {
  return extractErrorDetail(error) || error?.message || '未知错误'
}

export function handleHttpError(error: any): ErrorConfig {
  if (error.code === 'ERR_NETWORK' || error.message?.includes('Network')) {
    return {
      type: ErrorType.NETWORK,
      message: '网络请求失败。',
      suggestion: '请检查网络连接和后端服务状态。',
    }
  }

  const status = error.response?.status
  const detail = extractErrorDetail(error)
  const matchedConfig = errorConfigs[status]

  if (matchedConfig) {
    return {
      ...matchedConfig,
      message: detail || matchedConfig.message,
    }
  }

  return (
    {
      type: ErrorType.UNKNOWN,
      message: detail || error.message || '未知错误',
      suggestion: '如果问题持续存在，请联系支持人员。',
    }
  )
}

export function showError(config: ErrorConfig) {
  const message = config.suggestion ? `${config.message} ${config.suggestion}` : config.message

  if (config.showNotification || config.type === ErrorType.AUTH) {
    ElNotification({
      title: '请求失败',
      message,
      type: 'error',
      duration: config.duration || 8000,
    })
    return
  }

  ElMessage({
    message,
    type: 'error',
    duration: config.duration || 5000,
    showClose: true,
  })
}
