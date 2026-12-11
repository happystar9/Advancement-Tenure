import { useSearchParams } from 'react-router-dom'
import ChairOverviewCards from '../components/chair/chair-overview-cards.jsx'
import { FACULTY_PAGE_CLASS } from '../components/landing/faculty-overview-back.jsx'
import LandingBackButton from '../components/landing/landing-back-button.jsx'
import UnderReviewNotice from '../components/role/under-review-notice.jsx'
import OfficeFacultyScreen from '../components/office-faculty/office-faculty-screen.jsx'
import { isOfficeFacultyView } from '../lib/office-faculty/office-faculty-views.js'
import useChairHome from '../hooks/chair/use-chair-home.js'
import RoleTablesPanel from '../components/role/role-tables-panel.jsx'

const FACULTY_TABLE = 'department-faculty'
const LETTERS_VIEW = 'letters'

function ChairPage({ facultyId }) {
  const [searchParams, setSearchParams] = useSearchParams()
  const viewer = {
    facultyId,
    roleName: 'department_chair',
  }
  const counts = useChairHome(viewer, FACULTY_TABLE)
  const view = searchParams.get('view') || ''

  function goTo(nextView, params = {}) {
    setSearchParams(nextView ? { view: nextView, ...params } : {})
  }

  if (isOfficeFacultyView(view)) {
    return (
      <OfficeFacultyScreen
        view={view}
        selectedFacultyId={searchParams.get('faculty')}
        viewer={viewer}
        tableId={FACULTY_TABLE}
        onNavigate={goTo}
      />
    )
  }

  if (view === LETTERS_VIEW) {
    const scope = searchParams.get('scope')

    return (
      <div className={FACULTY_PAGE_CLASS}>
        <LandingBackButton onClick={() => goTo('')} label="Back to overview" />
        <RoleTablesPanel
          roleName={viewer.roleName}
          facultyId={facultyId}
          tableId="fet-letters"
          hasFilterToggle
          initialFilters={scope ? { scope } : undefined}
        />
      </div>
    )
  }

  return (
    <div className={FACULTY_PAGE_CLASS}>
      <UnderReviewNotice facultyId={viewer.facultyId} />
      <ChairOverviewCards counts={counts} onNavigate={goTo} />
    </div>
  )
}

export default ChairPage
