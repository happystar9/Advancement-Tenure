const TEAMS_TABLE = 'admin-fet-teams'
const NEEDS_FET_TABLE = 'dean-needs-fet'

const VIEW_TABLES = {
  letters: 'fet-letters',
  'needs-fet': NEEDS_FET_TABLE,
  'fet-progress': TEAMS_TABLE,
  'past-fet': 'admin-past-fet-teams',
}

// Current and past FET teams share one list/table choice so it carries over when switching between them.
const FET_TEAM_VIEWS = new Set(['fet-progress', 'past-fet'])

export { FET_TEAM_VIEWS, NEEDS_FET_TABLE, TEAMS_TABLE, VIEW_TABLES }
