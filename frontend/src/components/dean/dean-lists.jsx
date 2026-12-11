import RoleTablesPanel from '../role/role-tables-panel.jsx'
import { PAST_TEAMS_VIEW, fetTeamActionsFor, fetTeamRowHint } from '../../lib/fet-progress/fet-team-actions.js'
import { FET_TEAM_VIEWS, NEEDS_FET_TABLE, TEAMS_TABLE, VIEW_TABLES } from './dean-views.js'
import { SMALL_PRIMARY_BUTTON } from '../button-styles.js'

function deanExpandActions(tableId, row, { openCreateFor }) {
  if (tableId !== NEEDS_FET_TABLE || row.hasFetTeam) {
    return []
  }

  return [{
    label: 'Create evaluation team',
    hint: 'Click to create FET',
    onClick: function createForRow() {
      openCreateFor({ id: row.facultyId, reviewType: row.reviewType })
    },
  }]
}

function rowNavigateFor(view, { openEdit, openProgress, openCreateFor }) {
  // A past year's card may already have a team; it opens that review's progress instead.
  if (VIEW_TABLES[view] === NEEDS_FET_TABLE) {
    return (row) => (row.hasFetTeam ? openProgress(row) : openCreateFor({ id: row.facultyId, reviewType: row.reviewType }))
  }

  if (view === PAST_TEAMS_VIEW) {
    return openProgress
  }

  return FET_TEAM_VIEWS.has(view) ? openEdit : undefined
}

function deanRowHint(view) {
  return function rowHint(row) {
    return FET_TEAM_VIEWS.has(view) ? fetTeamRowHint(view, row) : `Open ${row.name}`
  }
}

function teamsEmptyAction(tableId, onNavigate) {
  if (tableId !== TEAMS_TABLE || !onNavigate) {
    return undefined
  }

  return { label: 'View faculty needing a FET', onClick: () => onNavigate('needs-fet') }
}

function DeanLists({
  view,
  filters,
  group,
  facultyId,
  fetTeamLayout,
  onFetTeamLayoutChange,
  onCreate,
  openEdit,
  openProgress,
  openCreateFor,
  onNavigate,
}) {
  const tableId = VIEW_TABLES[view]
  const isNeedsFet = tableId === NEEDS_FET_TABLE

  return (
    <RoleTablesPanel
      key={tableId}
      roleName="division_dean"
      facultyId={facultyId}
      tableId={tableId}
      hasFilterToggle
      fetTeamLayout={fetTeamLayout}
      onFetTeamLayoutChange={onFetTeamLayoutChange}
      initialFilters={filters}
      initialGroup={group}
      belowFiltersExtra={isNeedsFet ? (
        <button type="button" onClick={onCreate} className={SMALL_PRIMARY_BUTTON}>
          Create evaluation team
        </button>
      ) : null}
      onRowNavigate={rowNavigateFor(view, { openEdit, openProgress, openCreateFor })}
      fetTeamActions={fetTeamActionsFor(view, { openProgress, openEdit })}
      emptyAction={teamsEmptyAction(tableId, onNavigate)}
      getRowHint={deanRowHint(view)}
      getExpandActions={function expandActions(row, id) {
        return deanExpandActions(id, row, { openCreateFor })
      }}
    />
  )
}

export default DeanLists
