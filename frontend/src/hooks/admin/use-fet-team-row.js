import { TABLES } from '../../lib/table/role-tables.js'
import useTableQuery from '../table/use-table-query.js'

const ALL_ROWS = {}

// Keeps the opened FET team row current, so due dates refresh after they are changed.
function useFetTeamRow(tableId, openedRow) {
  const query = useTableQuery(TABLES[tableId], tableId, ALL_ROWS, null, 'admin')
  const latest = (query.data?.rows ?? []).find((row) => row.id === openedRow.id)

  return latest ? { ...openedRow, ...latest } : openedRow
}

export default useFetTeamRow
