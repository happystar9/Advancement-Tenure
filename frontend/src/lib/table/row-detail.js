const RESPONSE_ROLES = new Set(['faculty_member', 'department_chair', 'division_dean'])

const CASE_TABS = [
  ['faculty', 'Review Faculty Dossier'],
  ['observation', 'Course Observations'],
  ['comprehensive', 'Comprehensive Review'],
  ['letter', 'Letter of Recommendation'],
]

function isLetterResponseRole(roleName) {
  return RESPONSE_ROLES.has(roleName)
}

function caseTabLabel(id) {
  const tab = CASE_TABS.find(([tabId]) => tabId === id)

  return tab ? tab[1] : id
}

function rowDetailReviewerName({ assignedName, roleName, row }) {
  return assignedName || (roleName === 'department_chair' ? row.chair : row.dean) || ''
}

function teamForReview(teams, reviewId) {
  return (teams ?? []).find((item) => String(item.reviewId) === String(reviewId)) ?? null
}

function profileTeam(team, row) {
  if (team) {
    return team
  }

  return {
    faculty: row.name,
    department: row.department,
    division: row.division,
    reviewType: row.reviewType,
    reviewTypeLabel: row.reviewTypeLabel,
    targetRank: row.targetRank,
    chair: row.chair,
    lead: row.fetLead,
    members: row.fetTeam,
    due: row.due,
  }
}

export {
  CASE_TABS,
  caseTabLabel,
  isLetterResponseRole,
  profileTeam,
  rowDetailReviewerName,
  teamForReview,
}
