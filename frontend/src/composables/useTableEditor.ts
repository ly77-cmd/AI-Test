import { computed, onUnmounted, reactive, ref, watch } from 'vue'
import { ElMessage } from 'element-plus'
import Handsontable from 'handsontable'
import 'handsontable/styles/handsontable.css'
import { templateApi } from '@/api/template'
import { testcaseApi } from '@/api/testcase'
import type { ColumnDef } from '@/types/template'
import type {
  HotColumnSettings,
  SaveStatus,
  SelectionCoords,
  TableEditorProps,
  UndoItem,
  ValidationError,
  ValidationResult,
} from '@/components/TableEditor/types'

const columnTypeMap: Record<string, Partial<HotColumnSettings>> = {
  text: { type: 'text' },
  textarea: { type: 'text', width: 300 },
  select: { type: 'dropdown' },
  date: { type: 'date', dateFormat: 'YYYY-MM-DD', correctFormat: true },
  number: { type: 'numeric', format: '0,0.00' },
  rich_text: { type: 'text', width: 300 },
}

type ChangeSource = string | undefined

function cloneRows(data: any[][]): any[][] {
  return JSON.parse(JSON.stringify(data))
}

function normalizeRows(data?: any[][]): any[][] {
  if (!data || data.length === 0) {
    return [[]]
  }
  return cloneRows(data)
}

function buildHotColumns(columns: ColumnDef[]): HotColumnSettings[] {
  return columns.map((column) => {
    const baseConfig = columnTypeMap[column.field_type] || columnTypeMap.text
    const settings: HotColumnSettings = {
      ...baseConfig,
      title: `${column.name}${column.required ? ' *' : ''}`,
      width: column.width || baseConfig.width || 150,
      placeholder: column.placeholder || `请输入${column.name}`,
    }

    if (column.field_type === 'select' && column.options?.length) {
      settings.source = column.options
    }

    if (column.validation_rules || column.required) {
      settings.validator = (_value: unknown, callback: (isValid: boolean) => void) => {
        const value = _value

        if (column.required && (!value || String(value).trim() === '')) {
          callback(false)
          return
        }

        if (
          column.validation_rules?.max_length &&
          value &&
          String(value).length > column.validation_rules.max_length
        ) {
          callback(false)
          return
        }

        if (column.validation_rules?.pattern && value) {
          try {
            const regex = new RegExp(column.validation_rules.pattern)
            if (!regex.test(String(value))) {
              callback(false)
              return
            }
          } catch {
            callback(false)
            return
          }
        }

        callback(true)
      }
    }

    return settings
  })
}

export function useTableEditor(props: TableEditorProps) {
  const hotRef = ref<any>(null)
  let hotInstance: Handsontable | null = null
  let pendingPreviousData: any[][] | null = null

  const tableData = ref<any[][]>(normalizeRows(props.initialData))
  const hasUnsavedChanges = ref(false)
  const saveStatus = ref<SaveStatus>('saved')
  const selection = reactive<SelectionCoords>({
    startRow: 0,
    startCol: 0,
    endRow: 0,
    endCol: 0,
  })
  const undoStack = ref<UndoItem[]>([])
  const redoStack = ref<UndoItem[]>([])
  const validationErrors = ref<ValidationError[]>([])
  const resolvedColumns = ref<ColumnDef[]>(props.templateColumns || [])

  const totalRows = computed(() => tableData.value.length)
  const selectedRowCount = computed(() => Math.abs(selection.endRow - selection.startRow) + 1)

  let saveTimer: ReturnType<typeof setTimeout> | null = null
  let validationDebounceTimer: ReturnType<typeof setTimeout> | null = null

  async function loadTemplateColumns(templateId: number | string) {
    try {
      const template = await templateApi.detail(Number(templateId))
      resolvedColumns.value = template.columns_def || []
    } catch {
      console.warn('加载模板字段失败')
      resolvedColumns.value = []
    }
  }

  function getHotInstance(): Handsontable | null {
    if (!hotInstance && hotRef.value?.hotInstance) {
      hotInstance = hotRef.value.hotInstance
    }
    return hotInstance
  }

  function getData(): any[][] {
    const instance = getHotInstance()
    if (!instance) {
      return cloneRows(tableData.value)
    }

    const source = instance.getSourceData()
    if (Array.isArray(source) && Array.isArray(source[0])) {
      return cloneRows(source as any[][])
    }

    return (source as any[]).map((row) => Object.values(row as object)) as any[][]
  }

  function setData(data: any[][]) {
    const nextData = normalizeRows(data)
    tableData.value = nextData
    const instance = getHotInstance()
    if (instance) {
      instance.loadData(nextData)
    }
  }

  function syncTableData() {
    tableData.value = normalizeRows(getData())
  }

  function insertRows(index: number, count = 1) {
    const instance = getHotInstance()
    if (!instance) {
      return
    }
    instance.alter('insert_row_below', index - 1, count)
  }

  function appendRows(count = 1) {
    const instance = getHotInstance()
    if (!instance) {
      return
    }
    insertRows(instance.countRows() + 1, count)
  }

  function deleteRows(rows: number[]) {
    const instance = getHotInstance()
    if (!instance) {
      return
    }
    const sortedRows = [...rows].sort((a, b) => b - a)
    sortedRows.forEach((row) => {
      instance.alter('remove_row', row)
    })
  }

  function copySelection(): string {
    const instance = getHotInstance()
    if (!instance) {
      return ''
    }

    const selected = instance.getSelected()
    if (!selected || selected.length === 0) {
      return ''
    }

    const [startRow, startCol, endRow, endCol] = selected[0]
    const minRow = Math.min(startRow, endRow)
    const maxRow = Math.max(startRow, endRow)
    const minCol = Math.min(startCol, endCol)
    const maxCol = Math.max(startCol, endCol)
    const rows: string[] = []

    for (let row = minRow; row <= maxRow; row += 1) {
      const cells: string[] = []
      for (let col = minCol; col <= maxCol; col += 1) {
        cells.push(instance.getDataAtCell(row, col) ?? '')
      }
      rows.push(cells.join('\t'))
    }

    const result = rows.join('\n')
    navigator.clipboard.writeText(result).catch(() => {})
    return result
  }

  function getSelectedRange() {
    const instance = getHotInstance()
    if (!instance) {
      return null
    }

    const selected = instance.getSelected()
    if (!selected || selected.length === 0) {
      return null
    }

    const [startRow, startCol, endRow, endCol] = selected[0]
    return {
      instance,
      minRow: Math.min(startRow, endRow),
      maxRow: Math.max(startRow, endRow),
      minCol: Math.min(startCol, endCol),
      maxCol: Math.max(startCol, endCol),
    }
  }

  async function pasteData() {
    try {
      const text = await navigator.clipboard.readText()
      if (!text) {
        return
      }

      const instance = getHotInstance()
      if (!instance) {
        return
      }

      const rows = text.split('\n').map((line) => line.split('\t'))
      const selected = instance.getSelected()
      if (!selected) {
        return
      }

      const [startRow, startCol] = selected[0]
      rows.forEach((row, rowIndex) => {
        row.forEach((cell, colIndex) => {
          instance.setDataAtCell(startRow + rowIndex, startCol + colIndex, cell)
        })
      })
    } catch {
      ElMessage.warning('无法读取剪贴板内容')
    }
  }

  function clearSelectedCells(): number {
    const range = getSelectedRange()
    if (!range) {
      return 0
    }

    const changes: Array<[number, number, string]> = []
    for (let row = range.minRow; row <= range.maxRow; row += 1) {
      for (let col = range.minCol; col <= range.maxCol; col += 1) {
        changes.push([row, col, ''])
      }
    }

    if (!changes.length) {
      return 0
    }

    range.instance.setDataAtCell(changes, 'edit')
    return changes.length
  }

  function clearSelectedRows(): number {
    const range = getSelectedRange()
    if (!range) {
      return 0
    }

    const colCount = range.instance.countCols()
    const changes: Array<[number, number, string]> = []

    for (let row = range.minRow; row <= range.maxRow; row += 1) {
      for (let col = 0; col < colCount; col += 1) {
        changes.push([row, col, ''])
      }
    }

    if (!changes.length) {
      return 0
    }

    range.instance.setDataAtCell(changes, 'edit')
    return range.maxRow - range.minRow + 1
  }

  function clearSelectedColumns(): number {
    const range = getSelectedRange()
    if (!range) {
      return 0
    }

    const rowCount = range.instance.countRows()
    const changes: Array<[number, number, string]> = []

    for (let row = 0; row < rowCount; row += 1) {
      for (let col = range.minCol; col <= range.maxCol; col += 1) {
        changes.push([row, col, ''])
      }
    }

    if (!changes.length) {
      return 0
    }

    range.instance.setDataAtCell(changes, 'edit')
    return range.maxCol - range.minCol + 1
  }

  function clearAllCells(): number {
    const instance = getHotInstance()
    if (!instance) {
      return 0
    }

    const rowCount = instance.countRows()
    const colCount = instance.countCols()
    const changes: Array<[number, number, string]> = []

    for (let row = 0; row < rowCount; row += 1) {
      for (let col = 0; col < colCount; col += 1) {
        changes.push([row, col, ''])
      }
    }

    if (!changes.length) {
      return 0
    }

    instance.setDataAtCell(changes, 'edit')
    return changes.length
  }

  function undo() {
    if (undoStack.value.length === 0) {
      return
    }

    const item = undoStack.value.pop()!
    redoStack.value.push({
      changes: item.changes,
      timestamp: Date.now(),
      previousData: cloneRows(getData()),
    })
    setData(item.previousData)
    hasUnsavedChanges.value = true
    saveStatus.value = 'unsaved'
  }

  function redo() {
    if (redoStack.value.length === 0) {
      return
    }

    const item = redoStack.value.pop()!
    undoStack.value.push({
      changes: item.changes,
      timestamp: Date.now(),
      previousData: cloneRows(getData()),
    })
    setData(item.previousData)
    hasUnsavedChanges.value = true
    saveStatus.value = 'unsaved'
  }

  function findAllMatches(
    findText: string,
    options?: { caseSensitive?: boolean; wholeWord?: boolean; useRegex?: boolean }
  ): Array<{ row: number; col: number; value: string }> {
    const instance = getHotInstance()
    if (!instance || !findText) {
      return []
    }

    const results: Array<{ row: number; col: number; value: string }> = []
    const data = getData()

    data.forEach((row, rowIndex) => {
      row.forEach((cell, colIndex) => {
        const cellText = String(cell ?? '')
        let isMatch = false

        if (options?.useRegex) {
          try {
            const regex = new RegExp(findText, options.caseSensitive ? 'g' : 'gi')
            isMatch = regex.test(cellText)
          } catch {
            isMatch = false
          }
        } else if (options?.wholeWord) {
          const flags = options.caseSensitive ? 'g' : 'gi'
          const escaped = findText.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')
          isMatch = new RegExp(`\\b${escaped}\\b`, flags).test(cellText)
        } else {
          isMatch = options?.caseSensitive
            ? cellText.includes(findText)
            : cellText.toLowerCase().includes(findText.toLowerCase())
        }

        if (isMatch) {
          results.push({ row: rowIndex, col: colIndex, value: cellText })
        }
      })
    })

    return results
  }

  function replaceAllMatches(
    findText: string,
    replaceText: string,
    options?: { caseSensitive?: boolean; wholeWord?: boolean; useRegex?: boolean }
  ): number {
    const instance = getHotInstance()
    if (!instance || !findText) {
      return 0
    }

    const matches = findAllMatches(findText, options)
    matches.forEach(({ row, col }) => {
      instance.setDataAtCell(row, col, replaceText)
    })

    return matches.length
  }

  function fillSelection(value: string) {
    const instance = getHotInstance()
    if (!instance) {
      return
    }

    const selected = instance.getSelected()
    if (!selected) {
      return
    }

    const [startRow, startCol, endRow, endCol] = selected[0]
    const minRow = Math.min(startRow, endRow)
    const maxRow = Math.max(startRow, endRow)
    const minCol = Math.min(startCol, endCol)
    const maxCol = Math.max(startCol, endCol)

    for (let row = minRow; row <= maxRow; row += 1) {
      for (let col = minCol; col <= maxCol; col += 1) {
        instance.setDataAtCell(row, col, value)
      }
    }
  }

  function validateAll(): ValidationResult {
    const columns = resolvedColumns.value
    const data = getData()
    const errors: ValidationError[] = []

    data.forEach((row, rowIndex) => {
      columns.forEach((column, colIndex) => {
        const value = row[colIndex]

        if (column.required && (!value || String(value).trim() === '')) {
          errors.push({
            row: rowIndex,
            col: colIndex,
            message: `“${column.name}”为必填项`,
          })
        }

        if (
          value &&
          column.validation_rules?.max_length &&
          String(value).length > column.validation_rules.max_length
        ) {
          errors.push({
            row: rowIndex,
            col: colIndex,
            message: `“${column.name}”长度不能超过 ${column.validation_rules.max_length} 个字符`,
          })
        }

        if (value && column.validation_rules?.pattern) {
          try {
            const regex = new RegExp(column.validation_rules.pattern)
            if (!regex.test(String(value))) {
              errors.push({
                row: rowIndex,
                col: colIndex,
                message: `“${column.name}”格式不正确`,
              })
            }
          } catch {
            errors.push({
              row: rowIndex,
              col: colIndex,
              message: `“${column.name}”的校验规则无效`,
            })
          }
        }
      })
    })

    validationErrors.value = errors
    return { isValid: errors.length === 0, errors }
  }

  function exportToCSV(): string {
    const headers = resolvedColumns.value.map((column) => column.name)
    const escapeCSV = (value: unknown): string => {
      const text = String(value ?? '')
      if (text.includes(',') || text.includes('"') || text.includes('\n')) {
        return `"${text.replace(/"/g, '""')}"`
      }
      return text
    }

    const lines = [headers.map(escapeCSV).join(',')]
    getData().forEach((row) => {
      lines.push(row.map(escapeCSV).join(','))
    })

    return lines.join('\n')
  }

  function exportToFile(filename = 'testcases.csv') {
    const csv = exportToCSV()
    const blob = new Blob(['\uFEFF' + csv], { type: 'text/csv;charset=utf-8;' })
    const link = document.createElement('a')
    link.href = URL.createObjectURL(blob)
    link.download = filename
    link.click()
    URL.revokeObjectURL(link.href)
  }

  function importFromCSV(csvString: string) {
    const lines = csvString.split('\n').filter((line) => line.trim())
    if (lines.length < 2) {
      return
    }

    lines.shift()
    const rows = lines.map((line) => {
      const result: string[] = []
      let current = ''
      let inQuotes = false

      for (let index = 0; index < line.length; index += 1) {
        const char = line[index]
        if (char === '"') {
          if (inQuotes && line[index + 1] === '"') {
            current += '"'
            index += 1
          } else {
            inQuotes = !inQuotes
          }
        } else if (char === ',' && !inQuotes) {
          result.push(current.replace(/^"|"$/g, '').replace(/""/g, '"'))
          current = ''
        } else {
          current += char
        }
      }

      result.push(current.replace(/^"|"$/g, '').replace(/""/g, '"'))
      return result
    })

    setData(rows)
    hasUnsavedChanges.value = true
    saveStatus.value = 'unsaved'
  }

  async function autoSave(): Promise<boolean> {
    if (!props.setId) {
      return false
    }
    if (saveStatus.value === 'saving') {
      return false
    }

    saveStatus.value = 'saving'

    try {
      const data = getData()
      await testcaseApi.saveSetData(Number(props.setId), {
        data_rows: data,
        comment: '自动保存',
      })
      tableData.value = normalizeRows(data)
      hasUnsavedChanges.value = false
      saveStatus.value = 'saved'
      ElMessage.success('更改已保存')
      return true
    } catch {
      saveStatus.value = 'error'
      ElMessage.error('保存更改失败')
      return false
    }
  }

  function beforeChange(changes: any[] | null, source?: ChangeSource) {
    if (!changes || changes.length === 0 || source === 'loadData') {
      return
    }
    pendingPreviousData = cloneRows(getData())
  }

  function handleDataChange(changes: any[] | null, source?: ChangeSource) {
    if (!changes || changes.length === 0 || source === 'loadData') {
      return
    }

    const previousData = pendingPreviousData || cloneRows(tableData.value)
    pendingPreviousData = null

    undoStack.value.push({
      changes,
      timestamp: Date.now(),
      previousData,
    })
    redoStack.value = []

    if (undoStack.value.length > 100) {
      undoStack.value = undoStack.value.slice(-100)
    }

    syncTableData()
    hasUnsavedChanges.value = true
    saveStatus.value = 'unsaved'

    if (saveTimer) {
      clearTimeout(saveTimer)
    }
    saveTimer = setTimeout(() => {
      autoSave()
    }, 30000)
  }

  function handleSelection(startRow: number, startCol: number, endRow: number, endCol: number) {
    Object.assign(selection, {
      startRow,
      startCol,
      endRow,
      endCol,
    })
  }

  function handleValidationError(
    isValid: boolean,
    _value: unknown,
    row: number,
    col: string | number
  ) {
    if (validationDebounceTimer) {
      clearTimeout(validationDebounceTimer)
    }

    validationDebounceTimer = setTimeout(() => {
      if (isValid) {
        return
      }

      const colDef = resolvedColumns.value[Number(col)]
      ElMessage.warning({
        message: `第 ${row + 1} 行，第 ${colDef?.name || col} 列校验失败`,
        duration: 2000,
      })
    }, 500)
  }

  function getHotSettings(): object {
    return {
      data: tableData.value,
      columns: buildHotColumns(resolvedColumns.value),
      rowHeaders: true,
      colHeaders: true,
      height: props.height || '100%',
      minRows: props.minRows || 20,
      stretchH: 'all',
      manualColumnResize: true,
      manualRowResize: true,
      contextMenu: {
        items: {
          row_above: { name: '上方插入行' },
          row_below: { name: '下方插入行' },
          hsep1: '---------',
          remove_row: { name: '删除行' },
          hsep2: '---------',
          undo: { name: '撤销' },
          redo: { name: '重做' },
          hsep3: '---------',
          copy: { name: '复制' },
          hsep4: '---------',
          alignment: { name: '对齐方式' },
        },
      },
      outsideClickDeselects: false,
      fillHandle: true,
      wordWrap: false,
      enterMoves: { row: 1, col: 0 },
      tabMoves: { row: 0, col: 1 },
      autoWrapRow: false,
      autoWrapCol: false,
      persistentState: true,
      renderer: 'text',
      className: 'htCenter htMiddle',
      licenseKey: 'non-commercial-and-evaluation',
      readOnly: props.readonly || false,
      beforeChange,
      afterChange: handleDataChange,
      afterSelectionEnd: handleSelection,
      afterValidate: handleValidationError,
    }
  }

  watch(
    () => props.initialData,
    (newData) => {
      if (newData) {
        setData(newData)
      }
    },
    { immediate: true }
  )

  watch(
    () => props.templateColumns,
    (columns) => {
      if (columns) {
        resolvedColumns.value = columns
      }
    },
    { immediate: true }
  )

  watch(
    () => props.templateId,
    async (templateId) => {
      if (templateId && !props.templateColumns) {
        await loadTemplateColumns(templateId)
      }
    },
    { immediate: true }
  )

  onUnmounted(() => {
    if (saveTimer) {
      clearTimeout(saveTimer)
    }
    if (validationDebounceTimer) {
      clearTimeout(validationDebounceTimer)
    }
    hotInstance = null
  })

  return {
    hotRef,
    tableData,
    hasUnsavedChanges,
    saveStatus,
    selection,
    undoStack,
    redoStack,
    validationErrors,
    totalRows,
    selectedRowCount,
    resolvedColumns,
    getHotInstance,
    getData,
    setData,
    insertRows,
    appendRows,
    deleteRows,
    copySelection,
    pasteData,
    clearSelectedCells,
    clearSelectedRows,
    clearSelectedColumns,
    clearAllCells,
    undo,
    redo,
    findAllMatches,
    replaceAllMatches,
    fillSelection,
    validateAll,
    exportToCSV,
    exportToFile,
    importFromCSV,
    autoSave,
    getHotSettings,
  }
}
