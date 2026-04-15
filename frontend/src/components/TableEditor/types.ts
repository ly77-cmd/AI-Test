import type { ColumnDef } from '@/types/template'

export type SaveStatus = 'saved' | 'saving' | 'unsaved' | 'error'

export interface SelectionCoords {
  startRow: number
  startCol: number
  endRow: number
  endCol: number
}

export interface UndoItem {
  changes: any[]
  timestamp: number
  previousData: any[][]
}

export interface ValidationError {
  row: number
  col: number
  message: string
}

export interface ValidationResult {
  isValid: boolean
  errors: ValidationError[]
}

export interface TableEditorProps {
  templateId: number | string
  templateColumns?: ColumnDef[]
  initialData?: any[][]
  readonly?: boolean
  height?: string | number
  minRows?: number
  setId?: number | string
}

export interface HotColumnSettings {
  title?: string
  data?: string
  type?: string
  editor?: string | boolean
  renderer?: string | Function
  validator?: Function | RegExp
  source?: any[] | string[] | (() => any[])
  width?: number | null
  readOnly?: boolean
  dateFormat?: string
  correctFormat?: boolean
  format?: string
  className?: string
  placeholder?: string
}
