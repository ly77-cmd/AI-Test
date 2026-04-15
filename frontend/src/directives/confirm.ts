import { ElMessageBox } from 'element-plus'

interface ConfirmOptions {
  message?: string
  title?: string
  confirmText?: string
  cancelText?: string
  type?: 'warning' | 'info' | 'success' | 'error'
  handler?: () => void
}

const confirm = {
  mounted(el: HTMLElement, binding: { value?: ConfirmOptions | (() => void) }) {
    el.addEventListener('click', (e: Event) => {
      e.preventDefault()

      let options: ConfirmOptions

      if (typeof binding.value === 'function') {
        options = {
          message: '确定要执行此操作吗？',
          title: '操作确认',
          handler: binding.value,
        }
      } else if (binding.value && typeof binding.value === 'object') {
        options = binding.value
      } else {
        options = {
          message: '确定要执行此操作吗？',
          title: '操作确认',
        }
      }

      ElMessageBox.confirm(
        options.message || '确定要执行此操作吗？',
        options.title || '操作确认',
        {
          confirmButtonText: options.confirmText || '确定',
          cancelButtonText: options.cancelText || '取消',
          type: options.type || 'warning',
        }
      ).then(() => {
        if (options.handler) {
          options.handler()
        }
      }).catch(() => {})
    })
  },

  unmounted(el: HTMLElement) {
    el.removeEventListener('click', () => {})
  },
}

export default confirm
