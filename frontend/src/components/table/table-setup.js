import { createColumnHelper, rowExpandingFeature, tableFeatures } from '@tanstack/react-table'

const TABLE_FEATURES = tableFeatures({
  rowExpandingFeature,
})
const COLUMN_HELPER = createColumnHelper()
const EMPTY_ROWS = []

// A card-only column shows on cards but not as a table column.
function toColumnDefs(columns) {
  return COLUMN_HELPER.columns(
    columns.filter((column) => !column.isCardOnly).map((column) =>
      COLUMN_HELPER.accessor((row) => (column.value ? column.value(row) : row[column.key]), {
        id: column.key,
        // A column can show something different in the table header than its card label.
        header: column.header ?? column.label,
        meta: column,
      }),
    ),
  )
}

function emptyMessage({ hasError, allCount, search = '', emptyLabel }) {
  if (hasError) {
    return 'Could not load this table.'
  }

  if (allCount === 0) {
    return emptyLabel || 'No rows to show.'
  }

  if (!String(search).trim()) {
    return 'No rows to show.'
  }

  return 'No rows match this search.'
}

export { EMPTY_ROWS, TABLE_FEATURES, emptyMessage, toColumnDefs }
