import { matchesAnyText } from '../table/list-helpers.js'

const SEARCH_KEYS = ['name', 'rank', 'department', 'division']
const SELECT_KEYS = ['department', 'division']

function orderFor(sort) {
  return {
    search: '',
    scope: 'all',
    year: '',
    sort: sort?.key ?? 'name',
    dir: sort?.dir ?? 'asc',
  }
}

function matchesSearch(row, search) {
  return matchesAnyText(SEARCH_KEYS.map((key) => row[key]), search)
}

function matchesFilters(row, filters) {
  const hasSelectMatch = SELECT_KEYS.every((key) => !filters[key] || row[key] === filters[key])

  return hasSelectMatch && matchesSearch(row, filters.search)
}

function selectOptionsFrom(rows) {
  return Object.fromEntries(SELECT_KEYS.map((key) => {
    const values = new Set(rows.map((row) => row[key]).filter(Boolean))

    return [key, [...values].sort()]
  }))
}

function sectionState(query, rows, filters) {
  return {
    rows: rows.filter((row) => matchesFilters(row, filters)),
    allCount: rows.length,
    isLoading: query.isPending,
    isFetching: query.isFetching,
    hasError: query.isError,
  }
}

// Each review row becomes one row per faculty member, keyed by faculty id so it lines up with the faculty list.
function facultyFromReviewRows(rows) {
  const seen = new Set()

  return rows.filter((row) => {
    if (seen.has(row.facultyId)) {
      return false
    }

    seen.add(row.facultyId)
    return true
  }).map((row) => ({ ...row, reviewId: row.reviewId ?? row.id, id: row.facultyId }))
}

// The faculty list minus anyone already shown in the top table, so nobody is listed twice.
function otherFaculty(facultyRows, topRows) {
  const topIds = new Set(topRows.map((row) => String(row.facultyId ?? row.id)))

  return facultyRows.filter((row) => !topIds.has(String(row.id)))
}

export { facultyFromReviewRows, orderFor, otherFaculty, sectionState, selectOptionsFrom }
