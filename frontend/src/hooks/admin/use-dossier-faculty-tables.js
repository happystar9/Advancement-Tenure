import { TABLES } from '../../lib/table/role-tables.js'
import useTableQuery from '../table/use-table-query.js'
import {
  facultyFromReviewRows,
  orderFor,
  otherFaculty,
  sectionState,
  selectOptionsFrom,
} from '../../lib/admin/faculty-split.js'

const EMPTY_ROWS = []

// Dossiers waiting for Academic Affairs come first; every other faculty member is listed once below them.
function useDossierFacultyTables(filters, needsSort, otherSort) {
  const needsQuery = useTableQuery(
    TABLES['admin-dossiers'],
    'admin-dossiers-all-faculty',
    orderFor(needsSort),
    null,
    'admin',
  )
  const facultyQuery = useTableQuery(
    TABLES['admin-faculty'],
    'admin-dossiers-other-faculty',
    orderFor(otherSort),
    null,
    'admin',
  )

  const needsRows = facultyFromReviewRows(needsQuery.data?.rows ?? EMPTY_ROWS)
  const otherRows = otherFaculty(facultyQuery.data?.rows ?? EMPTY_ROWS, needsRows)

  return {
    needs: sectionState(needsQuery, needsRows, filters),
    other: sectionState(facultyQuery, otherRows, filters),
    selectOptions: selectOptionsFrom([...needsRows, ...otherRows]),
  }
}

export default useDossierFacultyTables
