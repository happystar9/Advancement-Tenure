import { useQuery } from '@tanstack/react-query'
import { fetchTableData } from '../../api/table-data.js'

function keepSameTableData(tableId, facultyId) {
  const viewer = facultyId ?? ''

  return function placeholderData(previousData, previousQuery) {
    const previousKey = previousQuery?.queryKey

    if (previousKey?.[1] === tableId && previousKey?.[3] === viewer) {
      return previousData
    }

    return undefined
  }
}

function useTableQuery(table, tableId, filters, facultyId, roleName) {
  return useQuery({
    queryKey: ['table-data', tableId, filters, facultyId ?? '', roleName ?? ''],
    queryFn: () => fetchTableData(table, filters, facultyId),
    enabled: Boolean(table && tableId && !table.panel),
    placeholderData: keepSameTableData(tableId, facultyId),
  })
}

export default useTableQuery
