import useTableQuery from '../table/use-table-query.js'
import { TABLES } from '../../lib/table/role-tables.js'
import { countTeamGroups } from '../../lib/table/fet-groups.js'

const COUNT_FILTERS = {
  search: '',
  scope: 'all',
  year: '',
  sort: '',
  dir: 'asc',
}

function useDeanTableCount(tableId, facultyId, roleName) {
  return useTableQuery(TABLES[tableId], tableId, COUNT_FILTERS, facultyId, roleName)
}

function useDeanHome(facultyId, roleName) {
  const lettersQuery = useDeanTableCount('fet-letters', facultyId, roleName)
  const needsFetQuery = useDeanTableCount('dean-needs-fet', facultyId, roleName)
  const teamsQuery = useDeanTableCount('admin-fet-teams', facultyId, roleName)
  const facultyQuery = useDeanTableCount('division-faculty', facultyId, roleName)
  const teamGroups = countTeamGroups(teamsQuery.data?.rows)

  return {
    lettersAwaiting: lettersQuery.data?.needsActionCount,
    needsFet: needsFetQuery.data?.allCount,
    faculty: facultyQuery.data?.allCount,
    teams: teamsQuery.data?.allCount,
    teamGroups: teamsQuery.data ? teamGroups.groups : undefined,
    teamsBehind: teamsQuery.data ? teamGroups.behind : undefined,
  }
}

export default useDeanHome
