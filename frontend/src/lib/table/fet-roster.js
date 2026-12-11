import { isBlank } from '../blank-value.js'

function memberNames(fetTeam) {
  if (isBlank(fetTeam)) {
    return []
  }

  return fetTeam.split(',').map((name) => name.trim()).filter(Boolean)
}

// The lead comes first, followed by the members in the order the server sent them.
function fetRoster(row) {
  const lead = isBlank(row.fetLead) ? [] : [{ name: row.fetLead, isLead: true }]
  const members = memberNames(row.fetTeam).map((name) => ({ name, isLead: false }))

  return [...lead, ...members]
}

function findLead(team) {
  return (team?.roster ?? []).find((member) => member.role === 'Lead')
}

function leadName(team) {
  return findLead(team)?.name || ''
}

export { findLead, leadName }
export default fetRoster
