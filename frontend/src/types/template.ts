export type FieldType = 'text' | 'textarea' | 'select' | 'date' | 'number' | 'rich_text'

export interface ColumnDef {
  id: string
  name: string
  field_type: FieldType
  required?: boolean
  default_value?: any
  width?: number
  placeholder?: string
  options?: string[]
  validation_rules?: Record<string, any>
  order: number
}

export interface TemplateItem {
  id: number
  name: string
  description: string
  column_count: number
  is_builtin: boolean
  creator_name: string
  created_at: string
}

export interface TemplateDetail extends Omit<TemplateItem, 'column_count'> {
  columns_def: ColumnDef[]
}

export interface TemplateCreate {
  name: string
  description: string
  columns_def: ColumnDef[]
}

export interface TemplateUpdate {
  name?: string
  description?: string
  columns_def?: ColumnDef[]
}

export const FIELD_TYPE_OPTIONS = [
  { label: '单行文本', value: 'text' },
  { label: '多行文本', value: 'textarea' },
  { label: '下拉选择', value: 'select' },
  { label: '日期选择', value: 'date' },
  { label: '数字', value: 'number' },
  { label: '富文本', value: 'rich_text' },
] as const

export function generateColumnId(): string {
  return `col_${Date.now()}_${Math.random().toString(36).slice(2, 7)}`
}

export function createDefaultColumn(order: number): ColumnDef {
  return {
    id: generateColumnId(),
    name: '',
    field_type: 'text',
    required: false,
    default_value: '',
    width: 150,
    placeholder: '',
    options: [],
    validation_rules: {},
    order,
  }
}
