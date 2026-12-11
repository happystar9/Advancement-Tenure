const FOUR_MONTHS_MS = 4 * 30 * 24 * 60 * 60 * 1000

function isRecentFetForward(team, now = Date.now()) {
  if (!team?.isFetForward) {
    return true
  }

  const submittedAt = Date.parse(team.fetForwardChangedAt ?? '')

  if (Number.isNaN(submittedAt)) {
    return false
  }

  return now - submittedAt < FOUR_MONTHS_MS
}

function teamsForFaculty(teams, facultyId) {
  const id = String(facultyId ?? '')

  if (!id) {
    return []
  }

  return teams.filter((team) => (team.roster ?? []).some((member) => String(member.id) === id))
}

function reviewIdFromRow(row) {
  if (!row) {
    return null
  }

  if (row.reviewId) {
    return String(row.reviewId)
  }

  if (row.facultyId) {
    return String(row.id)
  }

  return null
}

function findOwnDraft(observations, facultyId) {
  const id = String(facultyId ?? '')

  if (!id) {
    return null
  }

  return (
    observations.find(
      (item) => String(item.observerFacultyId) === id && item.status === 'draft',
    ) ?? null
  )
}

function shouldDiscardObservationDraft(record, facultyId) {
  if (!record?.id || record.status !== 'draft') {
    return false
  }

  return String(record.observerFacultyId) === String(facultyId)
}

// Work from a member taken off the team stays, labeled so readers know they left.
function withRemovedLabel(name, isRemoved) {
  return isRemoved ? `${name} (removed from team)` : name
}

function observerName(observation, roster = []) {
  const member = roster.find(
    (item) => String(item.id) === String(observation?.observerFacultyId),
  )

  return withRemovedLabel(member?.name || observation?.observerName || 'Observer', observation?.isObserverRemoved)
}

function formStatusLabel(record) {
  if (!record) {
    return 'Not started'
  }

  if (record.status === 'submitted') {
    return 'Submitted'
  }

  return 'Draft'
}

function observationCaption(observations, roster) {
  const members = Array.isArray(roster) ? roster : []
  const memberCount = members.length

  if (memberCount === 0) {
    return 'None yet'
  }

  const submitted = new Set()

  for (const item of observations ?? []) {
    if (item?.status !== 'submitted' || !item.observerFacultyId) {
      continue
    }

    submitted.add(String(item.observerFacultyId))
  }

  const doneCount = members.filter((member) => submitted.has(String(member.id))).length

  if (doneCount === 0) {
    return 'None yet'
  }

  return `${doneCount}/${memberCount} members completed an observation`
}

function fetSidebarLabel(team, facultyId) {
  const name = String(team?.faculty || '').trim()
  const member = (team?.roster ?? []).find((person) => String(person.id) === String(facultyId))
  const place = member?.role === 'Lead' ? 'Lead' : 'Member'
  const title = `FET ${place}`

  return name ? `${title} (${name})` : title
}

export {
  fetSidebarLabel,
  findOwnDraft,
  formStatusLabel,
  isRecentFetForward,
  observationCaption,
  observerName,
  reviewIdFromRow,
  shouldDiscardObservationDraft,
  teamsForFaculty,
  withRemovedLabel,
}
