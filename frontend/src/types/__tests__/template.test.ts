import { describe, it, expect } from 'vitest'
import type { ColumnDef, TemplateDetail, TemplateItem } from '../template'
import { FIELD_TYPE_OPTIONS, generateColumnId, createDefaultColumn } from '../template'

describe('Template Types', () => {
  describe('ColumnDef', () => {
    it('should accept valid text column definition', () => {
      const col: ColumnDef = {
        id: 'col_1',
        name: '测试列',
        field_type: 'text',
        required: true,
        order: 0,
      }
      expect(col.id).toBeDefined()
      expect(col.name).toBe('测试列')
      expect(col.field_type).toBe('text')
      expect(col.required).toBe(true)
    })

    it('should accept valid select column with options', () => {
      const col: ColumnDef = {
        id: 'col_2',
        name: '优先级',
        field_type: 'select',
        required: true,
        options: ['P0-致命', 'P1-严重', 'P2-一般'],
        order: 1,
      }
      expect(col.options).toHaveLength(3)
      expect(col.options).toContain('P0-致命')
    })

    it('should accept all valid field types', () => {
      const validTypes: ColumnDef['field_type'][] = [
        'text', 'textarea', 'select', 'date', 'number', 'rich_text',
      ]
      validTypes.forEach((type) => {
        const col: ColumnDef = {
          id: `col_${type}`,
          name: `${type}列`,
          field_type: type,
          order: 0,
        }
        expect(['text', 'textarea', 'select', 'date', 'number', 'rich_text']).toContain(col.field_type)
      })
    })

    it('should allow optional fields with defaults', () => {
      const col: ColumnDef = {
        id: 'col_minimal',
        name: '最小列',
        field_type: 'text',
        order: 0,
      }
      expect(col.required).toBeUndefined()
      expect(col.default_value).toBeUndefined()
      expect(col.width).toBeUndefined()
      expect(col.placeholder).toBeUndefined()
      expect(col.options).toBeUndefined()
      expect(col.validation_rules).toBeUndefined()
    })

    it('should support rich_text field type', () => {
      const col: ColumnDef = {
        id: 'col_rich',
        name: '富文本列',
        field_type: 'rich_text',
        required: false,
        order: 5,
      }
      expect(col.field_type).toBe('rich_text')
    })
  })

  describe('TemplateItem', () => {
    it('should define a valid TemplateItem', () => {
      const item: TemplateItem = {
        id: 1,
        name: '标准模板',
        description: '标准测试用例模板',
        column_count: 12,
        is_builtin: false,
        creator_name: 'admin',
        created_at: '2024-01-15T10:30:00Z',
      }
      expect(item.id).toBe(1)
      expect(item.column_count).toBe(12)
      expect(item.is_builtin).toBe(false)
    })
  })

  describe('TemplateDetail', () => {
    it('should extend TemplateItem with columns_def', () => {
      const detail: TemplateDetail = {
        id: 1,
        name: '详细模板',
        description: '',
        is_builtin: false,
        creator_name: 'admin',
        created_at: '2024-01-01',
        columns_def: [
          { id: 'c1', name: 'ID', field_type: 'text', required: false, order: 0 },
          { id: 'c2', name: '名称', field_type: 'text', required: true, order: 1 },
        ],
      }
      expect(detail.columns_def).toHaveLength(2)
      expect(detail.columns_def[0].name).toBe('ID')
      expect(detail.columns_def[1].name).toBe('名称')
    })

    it('should support empty columns_def array', () => {
      const detail: TemplateDetail = {
        id: 2,
        name: '空列模板',
        description: '',
        is_builtin: false,
        creator_name: 'system',
        created_at: '2024-06-01',
        columns_def: [],
      }
      expect(detail.columns_def).toHaveLength(0)
    })
  })
})

describe('FIELD_TYPE_OPTIONS', () => {
  it('should contain all 6 field types', () => {
    expect(FIELD_TYPE_OPTIONS).toHaveLength(6)
  })

  it('should contain expected labels and values', () => {
    const values = FIELD_TYPE_OPTIONS.map((opt) => opt.value)
    expect(values).toContain('text')
    expect(values).toContain('textarea')
    expect(values).toContain('select')
    expect(values).toContain('date')
    expect(values).toContain('number')
    expect(values).toContain('rich_text')
  })

  it('should have matching labels for each value', () => {
    const optionMap = Object.fromEntries(FIELD_TYPE_OPTIONS.map((opt) => [opt.value, opt.label]))
    expect(optionMap['text']).toBe('单行文本')
    expect(optionMap['textarea']).toBe('多行文本')
    expect(optionMap['select']).toBe('下拉选择')
    expect(optionMap['date']).toBe('日期选择')
    expect(optionMap['number']).toBe('数字')
    expect(optionMap['rich_text']).toBe('富文本')
  })
})

describe('generateColumnId', () => {
  it('should generate IDs with "col_" prefix', () => {
    const id = generateColumnId()
    expect(id.startsWith('col_')).toBe(true)
  })

  it('should generate unique IDs across multiple calls', () => {
    const ids = new Set<string>()
    for (let i = 0; i < 100; i++) {
      ids.add(generateColumnId())
    }
    expect(ids.size).toBe(100)
  })

  it('should generate non-empty strings', () => {
    for (let i = 0; i < 10; i++) {
      const id = generateColumnId()
      expect(id.length).toBeGreaterThan(0)
    }
  })

  it('should contain timestamp component', () => {
    const id = generateColumnId()
    const parts = id.split('_')
    expect(parts.length).toBeGreaterThanOrEqual(3)
  })
})

describe('createDefaultColumn', () => {
  it('should create a column with default text type', () => {
    const col = createDefaultColumn(0)
    expect(col.field_type).toBe('text')
    expect(col.required).toBe(false)
    expect(col.order).toBe(0)
  })

  it('should assign given order value', () => {
    const col = createDefaultColumn(5)
    expect(col.order).toBe(5)
  })

  it('should generate unique ID for each call', () => {
    const col1 = createDefaultColumn(0)
    const col2 = createDefaultColumn(1)
    expect(col1.id).not.toBe(col2.id)
  })

  it('should set empty string defaults for optional fields', () => {
    const col = createDefaultColumn(0)
    expect(col.name).toBe('')
    expect(col.default_value).toBe('')
    expect(col.placeholder).toBe('')
    expect(col.options).toEqual([])
    expect(col.validation_rules).toEqual({})
  })

  it('should set default width of 150', () => {
    const col = createDefaultColumn(0)
    expect(col.width).toBe(150)
  })

  it('should produce a valid ColumnDef object', () => {
    const col = createDefaultColumn(0)
    expect(col.id).toBeDefined()
    expect(typeof col.name).toBe('string')
    expect(typeof col.field_type).toBe('string')
    expect(typeof col.required).toBe('boolean')
    expect(typeof col.order).toBe('number')
  })
})
