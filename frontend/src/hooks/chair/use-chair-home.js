import useTableQuery from '../table/use-table-query.js'
import { TABLES } from '../../lib/table/role-tables.js'

const COUNT_FILTERS = {
  search: '',
  scope: 'all',
  year: '',
  sort: '',
  dir: 'asc',
}

function useChairTableCount(tableId, viewer) {
  return useTableQuery(TABLES[tableId], tableId, COUNT_FILTERS, viewer.facultyId, viewer.roleName)
}

function useChairHome(viewer, facultyTableId) {
  const lettersQuery = useChairTableCount('fet-letters', viewer)
  const facultyQuery = useChairTableCount(facultyTableId, viewer)

  return {
    lettersAwaiting: lettersQuery.data?.needsActionCount,
    faculty: facultyQuery.data?.allCount,
  }
}

export default useChairHome
