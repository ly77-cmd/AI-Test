import service from '@/api/index'
import { ElMessage } from 'element-plus'

interface ExportColumn {
  name: string
  field: string
  width?: number
}

export interface ExportParams {
  format: 'excel' | 'csv' | 'word' | 'html'
  data: any[]
  columns: ExportColumn[]
  title?: string
}

export function useExport() {

  async function exportData(params: ExportParams) {
    try {
      const response: any = await service.post('/v1/export/export', {
        format: params.format,
        rows: params.data,
        columns: params.columns,
        title: params.title || 'export',
      }, {
        responseType: 'blob',
      })

      const blob = new Blob([response], {
        type: response.headers?.['content-type'] || 'application/octet-stream',
      })

      const url = window.URL.createObjectURL(blob)
      const link = document.createElement('a')
      link.href = url
      const extMap: Record<string, string> = {
        excel: 'xlsx',
        word: 'docx',
        csv: 'csv',
        html: 'html',
      }
      link.setAttribute('download', `${params.title || 'export'}.${extMap[params.format] || params.format}`)
      document.body.appendChild(link)
      link.click()
      document.body.removeChild(link)
      window.URL.revokeObjectURL(url)

      ElMessage.success(`成功导出为 ${params.format.toUpperCase()} 格式`)
    } catch (error) {
      ElMessage.error('导出失败')
      throw error
    }
  }

  function downloadBlob(data: Blob, filename: string) {
    const url = window.URL.createObjectURL(new Blob([data]))
    const link = document.createElement('a')
    link.href = url
    link.setAttribute('download', filename)
    document.body.appendChild(link)
    link.click()
    document.body.removeChild(link)
    window.URL.revokeObjectURL(url)
  }

  return { exportData, downloadBlob }
}
