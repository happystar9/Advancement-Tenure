const FET_GROUPS = [
  { id: 'dossier', label: 'FET Has Not Received Dossier', shortLabel: 'No dossier' },
  { id: 'observations', label: 'FET Creating Course Observations and Comprehensive Review', shortLabel: 'Observations and review' },
  { id: 'letter', label: 'FET Creating Letter of Recommendation and Viewing Responses', shortLabel: 'Letter and responses' },
  { id: 'needs-forwarding', label: 'Needing Forwarding to Provost', shortLabel: 'Needs Forward to Provost' },
  { id: 'awaiting-decisions', label: 'Awaiting Provost and President Recommendations', shortLabel: 'Awaiting Provost and President' },
  { id: 'awaiting-board', label: 'Waiting on Board Decision and Banner Update', shortLabel: 'Board and Banner' },
]

function progressGroups(rows) {
  return FET_GROUPS.map((group, index) => ({
    ...group,
    step: index + 1,
    tag: `Step ${index + 1} of ${FET_GROUPS.length}`,
    rows: rows.filter((row) => (row.fetGroup ?? 'dossier') === group.id),
  }))
}

function yearGroups(rows) {
  const years = [...new Set(rows.map((row) => row.year || 'Unknown year'))]
    .sort((left, right) => right.localeCompare(left))

  return years.map((year) => ({
    id: year,
    label: year,
    shortLabel: year,
    tag: 'Academic year',
    rows: rows.filter((row) => (row.year || 'Unknown year') === year),
  }))
}

function groupFetRows(rows, groupBy) {
  return groupBy === 'year' ? yearGroups(rows) : progressGroups(rows)
}

function countTeamGroups(rows) {
  const teams = rows ?? []
  const groups = {}

  for (const row of teams) {
    groups[row.fetGroup] = (groups[row.fetGroup] ?? 0) + 1
  }

  return {
    groups,
    behind: teams.filter((row) => !row.isFinished && row.isBehind).length,
  }
}

function groupAnchorId(id) {
  return `fet-group-${id}`
}

function scrollToGroup(id) {
  document.getElementById(groupAnchorId(id))?.scrollIntoView({ behavior: 'smooth', block: 'start' })
}

export { FET_GROUPS, countTeamGroups, groupAnchorId, groupFetRows, scrollToGroup }
