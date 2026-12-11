import formatTableDate from '../../../lib/table/format-table-date.js'
import { ACCESS_ROLE_OPTIONS } from '../../../lib/admin/manage-access/access-roles.js'
import BannerMatchCell from './banner-match-cell.jsx'

const BANNER_DIFFERS = 'differs'

function whenAndWho(date, person) {
  if (!date) {
    return '—'
  }

  return person ? `${formatTableDate(date)} by ${person}` : formatTableDate(date)
}

function grantedText(row) {
  if (!row.grantedAt) {
    return 'Before tracking'
  }

  return whenAndWho(row.grantedAt, row.grantedBy)
}

function roleText(row) {
  return row.place ? `${row.roleLabel}, ${row.place}` : row.roleLabel
}

const ACCESS_COLUMNS = [
  { key: 'name', label: 'Name', isName: true },
  { key: 'role', label: 'Role', value: roleText },
  // The table already shows the email under the name.
  { key: 'email', label: 'Email', isCardOnly: true },
  { key: 'status', label: 'Status', cell: 'status-dot' },
  { key: 'banner', label: 'Banner', render: (row) => <BannerMatchCell row={row} /> },
  { key: 'granted', label: 'Granted', value: grantedText },
  {
    key: 'revoked',
    label: 'Revoked',
    value: (row) => whenAndWho(row.revokedAt, row.revokedBy),
  },
]

const SCOPE_FILTER = {
  type: 'select',
  key: 'scope',
  label: 'Status',
  emptyLabel: 'Current access',
  options: [
    { value: 'revoked', label: 'Revoked' },
    { value: 'all', label: 'All' },
  ],
}

const ROLE_FILTER = {
  type: 'select',
  key: 'role',
  label: 'Role',
  emptyLabel: 'All roles',
  options: ACCESS_ROLE_OPTIONS,
}

const BANNER_FILTER = {
  type: 'select',
  key: 'banner',
  label: 'Banner',
  emptyLabel: 'Any',
  options: [{ value: BANNER_DIFFERS, label: 'Differs from Banner' }],
}

const ACCESS_FILTERS = [
  { type: 'search', placeholder: 'Search people...' },
  SCOPE_FILTER,
  ROLE_FILTER,
  BANNER_FILTER,
]

function differsFromBanner(row) {
  return row.banner?.status === BANNER_DIFFERS
}

const BANNER_ORDER = { differs: 0, not_pulled: 1, matches: 2 }

// Dates sort as ISO text; rows with no date sort last when ascending.
const SORT_VALUES = {
  name: (row) => row.name.toLowerCase(),
  role: (row) => roleText(row).toLowerCase(),
  email: (row) => row.email.toLowerCase(),
  status: (row) => row.status,
  banner: (row) => (row.banner ? BANNER_ORDER[row.banner.status] : 3),
  granted: (row) => row.grantedAt ?? '9999',
  revoked: (row) => row.revokedAt ?? '9999',
}

function compareValues(left, right) {
  if (typeof left === 'number' && typeof right === 'number') {
    return left - right
  }

  return String(left).localeCompare(String(right))
}

function sortAccessRows(rows, sort) {
  const sortValue = SORT_VALUES[sort?.key]

  if (!sortValue) {
    return rows
  }

  const direction = sort.dir === 'desc' ? -1 : 1

  return [...rows].sort((left, right) => direction * compareValues(sortValue(left), sortValue(right)))
}

export { ACCESS_COLUMNS, ACCESS_FILTERS, BANNER_DIFFERS, differsFromBanner, sortAccessRows }
