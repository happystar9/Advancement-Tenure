const PROGRESS_VIEW = 'fet-team-progress'
const ADMIN_PROGRESS_VIEW = 'admin-team-progress'
const CURRENT_TEAMS_VIEW = 'fet-progress'
const PAST_TEAMS_VIEW = 'past-fet'

function progressFilters(row, fromView) {
  return { team: String(row.id), from: fromView }
}

// Once the FET sends its packet on, the review is in the administrative steps, so it opens there instead.
function progressViewFor(row) {
  return isPastTeam(row) ? ADMIN_PROGRESS_VIEW : PROGRESS_VIEW
}

function isProgressView(view) {
  return view === PROGRESS_VIEW || view === ADMIN_PROGRESS_VIEW
}

function findTeam(teams, teamId) {
  return teams.find((team) => String(team.id) === String(teamId)) ?? null
}

const RETURN_PARAM = 'returnTo'
const STEP_PARAMS = ['step', 'stepFrom']

// The FET tile on the administrative progress opens the FET progress and remembers to come back.
function fetProgressFromAdminParams(searchParams) {
  const next = new URLSearchParams(searchParams)

  next.set('view', PROGRESS_VIEW)
  next.set(RETURN_PARAM, ADMIN_PROGRESS_VIEW)

  return next
}

function adminProgressReturnParams(searchParams) {
  if (searchParams.get(RETURN_PARAM) !== ADMIN_PROGRESS_VIEW) {
    return null
  }

  const next = new URLSearchParams(searchParams)

  next.set('view', ADMIN_PROGRESS_VIEW)
  next.delete(RETURN_PARAM)
  STEP_PARAMS.forEach((name) => next.delete(name))

  return next
}

function progressBackView(searchParams) {
  return searchParams.get('from') === PAST_TEAMS_VIEW ? PAST_TEAMS_VIEW : CURRENT_TEAMS_VIEW
}

function progressBackLabel(searchParams) {
  return progressBackView(searchParams) === PAST_TEAMS_VIEW ? 'Back to past FET teams' : 'Back to FET progress'
}

// A team whose packet has been sent on is a past team, the same rule the Past FET teams list uses.
function isPastTeam(row) {
  return Boolean(row?.isFetForward)
}

// Current teams: the name opens progress and the row offers progress or edit. Past teams open progress,
// or, when openPacket is given, offer progress or the packet in SharePoint. With openEndEarly, every
// current review can also be ended early.
function fetTeamActionsFor(view, { openProgress, openEdit, openPacket, openEndEarly }) {
  if (view !== CURRENT_TEAMS_VIEW) {
    return undefined
  }

  const viewProgress = { label: 'View FET progress', onClick: openProgress }
  const viewAdminProgress = { label: 'View Administrative progress', onClick: openProgress }
  const endEarlyChoices = openEndEarly ? [{ label: 'End review early', onClick: openEndEarly }] : []
  const packetChoices = openPacket ? [{ label: 'Download packet', onClick: openPacket }] : []
  const pastChoices = [viewAdminProgress, ...packetChoices, ...endEarlyChoices]
  const currentChoices = [viewProgress, { label: 'Edit FET team', onClick: openEdit }, ...endEarlyChoices]

  return {
    listHint: 'Select a name to view FET progress, or click anywhere else on a row to edit the FET team.',
    onNameClick: openProgress,
    getRowChoices: (row) => (isPastTeam(row) ? pastChoices : currentChoices),
  }
}

function fetTeamRowHint(view, row, { hasPacketChoice = false } = {}) {
  if (view === CURRENT_TEAMS_VIEW && (!isPastTeam(row) || hasPacketChoice)) {
    return `Click for options for ${row.name}`
  }

  return isPastTeam(row) ? `View Administrative progress for ${row.name}` : `View FET progress for ${row.name}`
}

export {
  ADMIN_PROGRESS_VIEW,
  adminProgressReturnParams,
  fetProgressFromAdminParams,
  CURRENT_TEAMS_VIEW,
  PAST_TEAMS_VIEW,
  PROGRESS_VIEW,
  fetTeamActionsFor,
  fetTeamRowHint,
  findTeam,
  isProgressView,
  progressBackLabel,
  progressBackView,
  progressFilters,
  progressViewFor,
}
