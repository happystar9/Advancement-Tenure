import { FACULTY_PAGE_CLASS } from '../landing/faculty-overview-back.jsx'
import LandingBackButton from '../landing/landing-back-button.jsx'
import OfficeActionPlans from './office-action-plans.jsx'
import OfficeFacultyList from './office-faculty-list.jsx'
import OfficeFacultyProgress from './office-faculty-progress.jsx'
import { ACTION_PLANS_VIEW, FACULTY_PROGRESS_VIEW, FACULTY_VIEW } from '../../lib/office-faculty/office-faculty-views.js'

// The chair's department faculty or the dean's division faculty, the review progress a row opens, and action plans.
function OfficeFacultyScreen({ view, selectedFacultyId, viewer, tableId, onNavigate }) {
  function openFor(nextView) {
    return function openRow(row) {
      onNavigate(nextView, { faculty: String(row.id) })
    }
  }

  if (view === ACTION_PLANS_VIEW) {
    return (
      <div className={FACULTY_PAGE_CLASS}>
        <LandingBackButton onClick={() => onNavigate('')} label="Back to overview" />
        <OfficeActionPlans viewer={viewer} facultyTableId={tableId} />
      </div>
    )
  }

  if (view === FACULTY_VIEW || !selectedFacultyId) {
    return (
      <div className={FACULTY_PAGE_CLASS}>
        <LandingBackButton onClick={() => onNavigate('')} label="Back to overview" />
        <OfficeFacultyList
          viewer={viewer}
          tableId={tableId}
          onOpenProgress={openFor(FACULTY_PROGRESS_VIEW)}
        />
      </div>
    )
  }

  return (
    <div className={FACULTY_PAGE_CLASS}>
      <LandingBackButton onClick={() => onNavigate(FACULTY_VIEW)} label="Back to faculty" />
      <OfficeFacultyProgress facultyId={selectedFacultyId} viewer={viewer} />
    </div>
  )
}

export default OfficeFacultyScreen
