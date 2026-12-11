export const ALL_ACKNOWLEDGED = 'All members have agreed or disagreed.'

export const FORM_D_UNREADY = 'Available after the FET lead submits the review.'
export const LETTER_UNREADY = 'Available after the letter is uploaded.'

export const FORM_D_PENDING_NOTICE =
  'All members must agree or disagree with the comprehensive review before the packet can be submitted.'
export const LETTER_PENDING_NOTICE =
  'All members must agree or disagree before the letter can be sent.'

export const ENDED_ACCESS_HELP = 'Ask an admin to extend it or remove them from the team.'

export const DECIDED_STATUSES = new Set(['agreed', 'disagreed', 'acknowledged'])

function isDecidedStatus(status) {
  return DECIDED_STATUSES.has(status)
}

function decidedAcknowledgmentRows(rows = []) {
  return rows.filter((row) => isDecidedStatus(row.status))
}

function acknowledgmentStatusLabel(status, formattedDate, isReady, unreadyLabel, isAccessEnded = false) {
  if (status === 'agreed' || status === 'acknowledged') {
    return formattedDate ? `Agreed on ${formattedDate}` : 'Agreed'
  }

  if (status === 'disagreed') {
    return formattedDate ? `Disagreed on ${formattedDate}` : 'Disagreed'
  }

  if (!isReady) {
    return unreadyLabel
  }

  return isAccessEnded ? 'Pending, access ended' : 'Pending'
}

function acknowledgmentStatusTone(status, isReady) {
  if (status === 'agreed' || status === 'acknowledged') {
    return 'text-green-700'
  }

  if (status === 'disagreed') {
    return 'text-red-700'
  }

  if (!isReady) {
    return 'text-gray-500'
  }

  return 'text-amber-800'
}

function viewerFacultyId(viewer) {
  return String(viewer?.facultyId || '')
}

function visibleAcknowledgmentRows(rows = [], viewer) {
  if (viewer?.roleName !== 'fet_member') {
    return rows
  }

  const viewerId = viewerFacultyId(viewer)

  if (!viewerId) {
    return []
  }

  return rows.filter((row) => String(row.facultyId) === viewerId)
}

function allRowsAcknowledged(rows = []) {
  return rows.length > 0 && rows.every((row) => isDecidedStatus(row.status))
}

function acknowledgmentNotice(isReady, allMembersAcknowledged, pendingNotice) {
  if (!isReady) {
    return null
  }

  if (allMembersAcknowledged) {
    return { tone: 'text-green-700', text: ALL_ACKNOWLEDGED }
  }

  return { tone: 'text-amber-800', text: pendingNotice }
}

function joinNames(names) {
  if (names.length <= 2) {
    return names.join(' and ')
  }

  return `${names.slice(0, -1).join(', ')}, and ${names.at(-1)}`
}

// isAccessEnded comes from the server. These members still count but cannot mark until an admin steps in.
function endedAccessNotice(rows = [], isReady = true) {
  const names = rows
    .filter((row) => row.isAccessEnded && !isDecidedStatus(row.status))
    .map((row) => row.name || 'An FET member')

  if (!isReady || !names.length) {
    return null
  }

  return `Waiting on ${joinNames(names)}, whose access has ended. ${ENDED_ACCESS_HELP}`
}

function rosterAcknowledgmentRows(roster = []) {
  return roster.map((member) => ({
    facultyId: String(member.id),
    name: member.name,
    role: member.role === 'Lead' ? 'Lead' : 'Member',
    status: 'pending',
    decidedAt: null,
  }))
}

function canAcknowledgeRow(row, viewer, isReady, onSave, isPacketClosed, isSent = false) {
  const viewerId = viewerFacultyId(viewer)

  if (!viewerId) {
    return false
  }

  return (
    Boolean(onSave) &&
    isReady &&
    !isPacketClosed &&
    !isSent &&
    String(row.facultyId) === viewerId
  )
}

function ownAcknowledgmentStatus(rows = [], viewer) {
  const viewerId = viewerFacultyId(viewer)

  if (!viewerId) {
    return ''
  }

  return rows.find((row) => String(row.facultyId) === viewerId)?.status || ''
}

export {
  acknowledgmentNotice,
  acknowledgmentStatusLabel,
  acknowledgmentStatusTone,
  allRowsAcknowledged,
  canAcknowledgeRow,
  decidedAcknowledgmentRows,
  endedAccessNotice,
  isDecidedStatus,
  ownAcknowledgmentStatus,
  rosterAcknowledgmentRows,
  viewerFacultyId,
  visibleAcknowledgmentRows,
}
