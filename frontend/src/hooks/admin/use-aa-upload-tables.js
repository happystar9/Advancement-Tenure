import { TABLES } from '../../lib/table/role-tables.js'
import useTableQuery from '../table/use-table-query.js'
import {
  facultyFromReviewRows,
  orderFor,
  otherFaculty,
  sectionState,
  selectOptionsFrom,
} from '../../lib/admin/faculty-split.js'

// Admin sees every faculty member; a chair or dean passes their own faculty table and role.
const ADMIN_SOURCE = { roleName: 'admin', facultyTable: TABLES['admin-faculty'], facultyTableId: 'aa-upload-faculty' }
const EMPTY_ROWS = []

function currentReviewTable(section) {
  return {
    ...TABLES[section.tableId],
    needsMou: false,
    needsAnnualEvaluation: false,
    currentReview: true,
  }
}

function neededFirst(rows, hasKey) {
  return [...rows].sort((left, right) => Number(Boolean(left[hasKey])) - Number(Boolean(right[hasKey])))
}

// Faculty in a current review come first; every other faculty member is listed once below them.
function useAaUploadTables(section, filters, currentSort, otherSort, source = ADMIN_SOURCE) {
  const currentQuery = useTableQuery(
    currentReviewTable(section),
    `${section.tableId}-current`,
    orderFor(currentSort),
    null,
    source.roleName,
  )
  const facultyQuery = useTableQuery(
    source.facultyTable,
    source.facultyTableId,
    orderFor(otherSort),
    null,
    source.roleName,
  )

  const reviewRows = facultyFromReviewRows(currentQuery.data?.rows ?? EMPTY_ROWS)
  const currentRows = currentSort ? reviewRows : neededFirst(reviewRows, section.hasKey)
  const otherRows = otherFaculty(facultyQuery.data?.rows ?? EMPTY_ROWS, currentRows)

  return {
    current: sectionState(currentQuery, currentRows, filters),
    other: sectionState(facultyQuery, otherRows, filters),
    selectOptions: selectOptionsFrom([...currentRows, ...otherRows]),
  }
}

export default useAaUploadTables
