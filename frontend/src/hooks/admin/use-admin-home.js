import useTableQuery from '../table/use-table-query.js'
import useAuditLogSummary from './use-audit-log-summary.js'
import useBannerConflictSummary from './use-banner-conflict-summary.js'
import useReviewAccessSummary from './use-review-access-summary.js'
import { TABLES } from '../../lib/table/role-tables.js'
import { countTeamGroups } from '../../lib/table/fet-groups.js'
import countNeedingFet from '../../lib/table/count-needing-fet.js'

const ROLE_NAME = 'admin'

const COUNT_FILTERS = {
  search: '',
  scope: 'all',
  year: '',
  sort: '',
  dir: 'asc',
}

function useAdminTableCount(tableId) {
  return useTableQuery(TABLES[tableId], tableId, COUNT_FILTERS, null, ROLE_NAME)
}

function useAdminHome() {
  const dossiersQuery = useAdminTableCount('admin-dossiers')
  const teamsQuery = useAdminTableCount('admin-fet-teams')
  const needsFetQuery = useAdminTableCount('admin-needs-fet')
  const facultyQuery = useAdminTableCount('admin-faculty')
  const needsMouQuery = useAdminTableCount('admin-needs-mou')
  const needsForwardingQuery = useAdminTableCount('admin-needs-forwarding')
  const auditSummaryQuery = useAuditLogSummary()
  const accessSummaryQuery = useReviewAccessSummary()
  const bannerConflictsQuery = useBannerConflictSummary()
  const teamGroups = countTeamGroups(teamsQuery.data?.rows)
  const bannerSummary = bannerConflictsQuery.data

  return {
    faculty: facultyQuery.data?.allCount,
    dossiers: dossiersQuery.data?.allCount,
    teams: teamsQuery.data?.allCount,
    teamGroups: teamsQuery.data ? teamGroups.groups : undefined,
    teamsBehind: teamsQuery.data ? teamGroups.behind : undefined,
    needsFet: needsFetQuery.data ? countNeedingFet(needsFetQuery.data.rows) : undefined,
    needsMou: needsMouQuery.data?.allCount,
    needsForwarding: needsForwardingQuery.data?.allCount,
    auditLogs: auditSummaryQuery.data,
    access: accessSummaryQuery.data,
    bannerConflicts: bannerSummary ? bannerSummary.open + (bannerSummary.missingRank ?? 0) : undefined,
  }
}

export default useAdminHome
