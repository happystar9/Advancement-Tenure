import { useState } from 'react'
import { useNavigate, useSearchParams } from 'react-router-dom'
import AdminOverviewCards from '../components/admin/overview/admin-overview-cards.jsx'
import AdminSection, { AdminHeader } from '../components/admin/overview/admin-section.jsx'
import AuditLogsPanel from '../components/admin/audit-logs/audit-logs-panel.jsx'
import BannerConflictsPanel from '../components/admin/banner-conflicts/banner-conflicts-panel.jsx'
import AccessPanel from '../components/admin/manage-access/access-panel.jsx'
import FetDueDatesSection from '../components/admin/due-dates/fet-due-dates-section.jsx'
import { AA_UPLOAD_VIEWS } from '../lib/admin/aa-upload/aa-upload-sections.js'
import AaUploadView from '../components/admin/aa-upload/aa-upload-view.jsx'
import AdminDossiersView from '../components/admin/dossiers/admin-dossiers-view.jsx'
import ReviewAccessPanel from '../components/admin/review-access/review-access-panel.jsx'
import { SMALL_PRIMARY_BUTTON } from '../components/button-styles.js'
import DeanFetFormView from '../components/dean/dean-fet-form-view.jsx'
import EndReviewEarlyDialog from '../components/fet-progress/end-review-early-dialog.jsx'
import FetProgressView from '../components/fet-progress/fet-progress-view.jsx'
import {
  ADMIN_PROGRESS_VIEW,
  PROGRESS_VIEW,
  fetTeamActionsFor,
  fetTeamRowHint,
  isProgressView,
  progressFilters,
  progressViewFor,
} from '../lib/fet-progress/fet-team-actions.js'
import { listFiltersFrom } from '../lib/fet-progress/list-filters.js'
import useAdminHome from '../hooks/admin/use-admin-home.js'
import useDeanFetForm from '../hooks/dean/use-dean-fet-form.js'
import useFetTeamLayout from '../hooks/dean/use-fet-team-layout.js'
import useOpenPacket from '../hooks/docs/use-open-packet.js'
import useViewer from '../hooks/login/use-viewer.js'

import RoleTablesPanel from '../components/role/role-tables-panel.jsx'
import EmailSettingsPanel from '../components/email-settings/email-settings-panel.jsx'

const TEAMS_TABLE = 'admin-fet-teams'
const PAST_TEAMS_TABLE = 'admin-past-fet-teams'
const PAST_TEAMS_VIEW = 'past-fet'
const FACULTY_TABLE = 'admin-faculty'
const NEEDS_FET_TABLE = 'admin-needs-fet'
const AUDIT_LOGS_VIEW = 'audit-logs'
const ACCESS_VIEW = 'access'
const BANNER_CONFLICTS_VIEW = 'banner-conflicts'
const MANAGE_ACCESS_VIEW = 'manage-access'
const EMAIL_SETTINGS_VIEW = 'email-settings'

const DOSSIERS_VIEW = 'dossiers'

const VIEW_TABLES = {
  forwarding: 'admin-needs-forwarding',
  'fet-progress': TEAMS_TABLE,
  [PAST_TEAMS_VIEW]: PAST_TEAMS_TABLE,
  'needs-fet': NEEDS_FET_TABLE,
  faculty: FACULTY_TABLE,
}

const TEAM_TABLES = new Set([TEAMS_TABLE, PAST_TEAMS_TABLE])

// Lists whose blue name opens a person tab on the tenure record instead of the row's own action.
const NAME_RECORD_TABLES = new Set([TEAMS_TABLE, PAST_TEAMS_TABLE, NEEDS_FET_TABLE])

const LIST_FILTER_KEYS = ['pace']

// Current and past FET teams share one list/table choice so it carries over when switching between them.
const FET_TEAM_VIEWS = new Set(['fet-progress', PAST_TEAMS_VIEW, PROGRESS_VIEW, ADMIN_PROGRESS_VIEW])

function adminExpandActions(tableId, row, { openCreateFor }) {
  if (tableId !== NEEDS_FET_TABLE || row.hasFetTeam) {
    return []
  }

  return [{
    label: 'Create evaluation team',
    onClick: function createForRow() {
      openCreateFor({ id: row.facultyId, reviewType: row.reviewType })
    },
  }]
}

// On current and past FET teams the name opens the person's tenure record; progress stays on the rest of the row.
function adminFetTeamActions(view, handlers) {
  const actions = fetTeamActionsFor(view, handlers)

  if (view === PAST_TEAMS_VIEW) {
    return { listHint: 'Select a name to edit their tenure record, or click anywhere else on a row to view Administrative progress.' }
  }

  if (!actions) {
    return undefined
  }

  return { ...actions, listHint: 'Select a name to edit their tenure record, or click anywhere else on a row for more options.' }
}

function adminRowHint(row, tableId) {
  if (TEAM_TABLES.has(tableId)) {
    return fetTeamRowHint(tableId === TEAMS_TABLE ? 'fet-progress' : PAST_TEAMS_VIEW, row, { hasPacketChoice: true })
  }

  if (tableId === FACULTY_TABLE) {
    return `Open faculty record for ${row.name}`
  }

  return `Open ${row.name}`
}

function tableTitleExtra(tableId, { openCreate }) {
  if (tableId === NEEDS_FET_TABLE) {
    return (
      <button type="button" onClick={openCreate} className={SMALL_PRIMARY_BUTTON}>
        Create evaluation team
      </button>
    )
  }

  return null
}

function tableEmptyAction(tableId, goTo) {
  if (tableId !== TEAMS_TABLE) {
    return undefined
  }

  return { label: 'View faculty needing a FET', onClick: () => goTo('needs-fet') }
}

function rowNavigateFor(tableId, { openCreateFor, openProgress, openTeam }) {
  // A past year's card may already have a team; it opens that review's progress instead.
  if (tableId === NEEDS_FET_TABLE) {
    return (row) => (row.hasFetTeam ? openProgress(row) : openCreateFor({ id: row.facultyId, reviewType: row.reviewType }))
  }

  if (tableId === PAST_TEAMS_TABLE) {
    return openProgress
  }

  return tableId === TEAMS_TABLE ? openTeam : undefined
}

function sectionContent(view, searchParams, goTo) {
  if (view === AUDIT_LOGS_VIEW) {
    return (
      <AuditLogsPanel
        key={searchParams.toString()}
        initialFilters={{
          from: searchParams.get('from') || '',
          to: searchParams.get('to') || '',
          reason: searchParams.get('reason') || '',
          unusual: searchParams.get('unusual') === 'true',
        }}
      />
    )
  }

  if (view === BANNER_CONFLICTS_VIEW) {
    return <BannerConflictsPanel />
  }

  if (view === MANAGE_ACCESS_VIEW) {
    return <AccessPanel />
  }

  if (view === EMAIL_SETTINGS_VIEW) {
    return <EmailSettingsPanel />
  }

  if (AA_UPLOAD_VIEWS[view]) {
    return (
      <AaUploadView
        key={searchParams.toString()}
        section={AA_UPLOAD_VIEWS[view]}
        initialFilters={listFiltersFrom(searchParams, LIST_FILTER_KEYS)}
        initialLayout={searchParams.get('layout') || ''}
        onSwitchSection={function switchSection(next, layout) {
          goTo(next.view, { layout })
        }}
      />
    )
  }

  if (view === DOSSIERS_VIEW) {
    return <AdminDossiersView key={searchParams.toString()} initialFilters={listFiltersFrom(searchParams, LIST_FILTER_KEYS)} />
  }

  if (view === ACCESS_VIEW) {
    return <ReviewAccessPanel key={searchParams.toString()} initialStatus={searchParams.get('status') || ''} />
  }

  return null
}

function AdminPeoplePage() {
  const viewer = useViewer()
  const navigate = useNavigate()
  const [searchParams] = useSearchParams()
  const counts = useAdminHome()
  const [openedTeam, setOpenedTeam] = useState(null)
  const [endingRow, setEndingRow] = useState(null)
  const form = useDeanFetForm({ facultyId: null, staffId: viewer.staffId, roleName: 'admin' })
  const view = searchParams.get('view') || ''
  const listTableId = VIEW_TABLES[view]
  const [fetTeamLayout, setFetTeamLayout] = useFetTeamLayout(view, FET_TEAM_VIEWS)
  const openPacket = useOpenPacket(viewer)

  function openTeam(row) {
    setOpenedTeam({ tableId: listTableId, row })
    form.openEdit(row)
  }

  function openProgress(row) {
    goTo(progressViewFor(row), progressFilters(row, view))
  }

  function goTo(nextView, filters = {}) {
    if (!nextView) {
      navigate('/home')
      return
    }

    const params = new URLSearchParams({ view: nextView, ...filters })
    navigate(`/home?${params.toString()}`)
  }

  if (form.isFetForm) {
    return (
      <DeanFetFormView form={form} isReviewTypeEditable onDelete={form.handleDelete}>
        {form.editingTeam && openedTeam ? (
          <FetDueDatesSection tableId={openedTeam.tableId} openedRow={openedTeam.row} viewer={viewer} />
        ) : null}
      </DeanFetFormView>
    )
  }

  const section = sectionContent(view, searchParams, goTo)

  if (section) {
    return <AdminSection onBack={() => goTo('')}>{section}</AdminSection>
  }

  if (isProgressView(view)) {
    return (
      <FetProgressView
        fet={form.fet}
        viewer={viewer}
        searchParams={searchParams}
        onBack={goTo}
        canEditDueDates
        canForward
        canOpenSteps
        Header={AdminHeader}
      />
    )
  }

  if (!listTableId) {
    return (
      <AdminSection>
        <AdminOverviewCards counts={counts} onNavigate={goTo} />
      </AdminSection>
    )
  }

  return (
    <AdminSection onBack={() => goTo('')}>
      <RoleTablesPanel
        key={searchParams.toString()}
        roleName="admin"
        tableId={listTableId}
        hasFilterToggle
        fetTeamLayout={fetTeamLayout}
        onFetTeamLayoutChange={setFetTeamLayout}
        initialFilters={listFiltersFrom(searchParams, LIST_FILTER_KEYS)}
        initialGroup={searchParams.get('group') || undefined}
        belowFiltersExtra={tableTitleExtra(listTableId, form)}
        emptyAction={tableEmptyAction(listTableId, goTo)}
        onRowNavigate={rowNavigateFor(listTableId, { openCreateFor: form.openCreateFor, openProgress, openTeam })}
        fetTeamActions={adminFetTeamActions(view, { openProgress, openEdit: openTeam, openPacket, openEndEarly: setEndingRow })}
        isNameRecordLink={NAME_RECORD_TABLES.has(listTableId)}
        getRowHint={adminRowHint}
        getExpandActions={function expandActions(row, id) {
          return adminExpandActions(id, row, form)
        }}
      />
      {endingRow ? <EndReviewEarlyDialog row={endingRow} viewer={viewer} onClose={() => setEndingRow(null)} /> : null}
    </AdminSection>
  )
}

export default AdminPeoplePage
