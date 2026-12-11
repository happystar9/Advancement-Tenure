import { useSearchParams } from 'react-router-dom'

import DeanFetFormView from '../components/dean/dean-fet-form-view.jsx'
import DeanLists from '../components/dean/dean-lists.jsx'
import DeanOverviewCards from '../components/dean/dean-overview-cards.jsx'
import FetProgressView from '../components/fet-progress/fet-progress-view.jsx'
import {
  ADMIN_PROGRESS_VIEW,
  PROGRESS_VIEW,
  isProgressView,
  progressFilters,
  progressViewFor,
} from '../lib/fet-progress/fet-team-actions.js'
import { listFiltersFrom } from '../lib/fet-progress/list-filters.js'
import { FET_TEAM_VIEWS, VIEW_TABLES } from '../components/dean/dean-views.js'
import { FACULTY_PAGE_CLASS } from '../components/landing/faculty-overview-back.jsx'
import LandingBackButton from '../components/landing/landing-back-button.jsx'
import UnderReviewNotice from '../components/role/under-review-notice.jsx'
import OfficeFacultyScreen from '../components/office-faculty/office-faculty-screen.jsx'
import { isOfficeFacultyView } from '../lib/office-faculty/office-faculty-views.js'
import useDeanFetForm from '../hooks/dean/use-dean-fet-form.js'
import useDeanHome from '../hooks/dean/use-dean-home.js'
import useFetTeamLayout from '../hooks/dean/use-fet-team-layout.js'

const LIST_FILTER_KEYS = ['scope', 'pace']

const LAYOUT_VIEWS = new Set([...FET_TEAM_VIEWS, PROGRESS_VIEW, ADMIN_PROGRESS_VIEW])

function DeanPage({ facultyId }) {
  const [searchParams, setSearchParams] = useSearchParams()
  const viewer = {
    facultyId,
    roleName: 'division_dean',
  }
  const counts = useDeanHome(viewer.facultyId, viewer.roleName)
  const form = useDeanFetForm(viewer)
  const view = searchParams.get('view') || ''
  const [fetTeamLayout, setFetTeamLayout] = useFetTeamLayout(view, LAYOUT_VIEWS)

  function goTo(nextView, filters = {}) {
    setSearchParams(nextView ? { view: nextView, ...filters } : {})
  }

  function openProgress(row) {
    goTo(progressViewFor(row), progressFilters(row, view))
  }

  if (form.isFetForm) {
    return <DeanFetFormView form={form} />
  }

  if (isOfficeFacultyView(view)) {
    return (
      <OfficeFacultyScreen
        view={view}
        selectedFacultyId={searchParams.get('faculty')}
        viewer={viewer}
        tableId="division-faculty"
        onNavigate={goTo}
      />
    )
  }

  if (isProgressView(view)) {
    return <FetProgressView fet={form.fet} viewer={viewer} searchParams={searchParams} onBack={goTo} />
  }

  if (!VIEW_TABLES[view]) {
    return (
      <div className={FACULTY_PAGE_CLASS}>
        <UnderReviewNotice facultyId={viewer.facultyId} />
        <DeanOverviewCards counts={counts} onNavigate={goTo} />
      </div>
    )
  }

  return (
    <div className={FACULTY_PAGE_CLASS}>
      <LandingBackButton onClick={() => goTo('')} label="Back to overview" />

      <DeanLists
        view={view}
        filters={listFiltersFrom(searchParams, LIST_FILTER_KEYS)}
        group={searchParams.get('group') || undefined}
        facultyId={viewer.facultyId}
        fetTeamLayout={fetTeamLayout}
        onFetTeamLayoutChange={setFetTeamLayout}
        onCreate={form.openCreate}
        openEdit={form.openEdit}
        openProgress={openProgress}
        openCreateFor={form.openCreateFor}
        onNavigate={goTo}
      />
    </div>
  )
}

export default DeanPage
