import { useMutation, useQueryClient } from '@tanstack/react-query'
import { uploadAcademicAffairsDocs } from '../../api/dossiers.js'
import { TABLES } from '../../lib/table/role-tables.js'
import useTableQuery from '../table/use-table-query.js'

const COUNT_FILTERS = {
  search: '',
  scope: 'all',
  year: '',
  sort: '',
  dir: 'asc',
}

function useAaUpload(viewer, section) {
  const client = useQueryClient()

  const upload = useMutation({
    mutationFn: ({ facultyId, files }) => uploadAcademicAffairsDocs(facultyId, section.path, files, viewer),
    onSuccess: () => client.invalidateQueries({ queryKey: ['table-data'] }),
  })

  return upload.mutateAsync
}

function useAaTablesRefresh() {
  const client = useQueryClient()

  return function refreshAaTables() {
    return client.invalidateQueries({ queryKey: ['table-data'] })
  }
}

// How many faculty in a current review still need a file in this section.
function useAaNeedsCount(section) {
  const query = useTableQuery(TABLES[section.tableId], section.tableId, COUNT_FILTERS, null, 'admin')

  return {
    hasLoaded: query.isSuccess || query.isError,
    isFetching: query.isFetching,
    count: query.data?.allCount ?? 0,
  }
}

export { useAaNeedsCount, useAaTablesRefresh }

export default useAaUpload
