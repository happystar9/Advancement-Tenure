const FACULTY_VIEW = 'faculty'
const FACULTY_PROGRESS_VIEW = 'faculty-progress'
const ACTION_PLANS_VIEW = 'action-plans'

const OFFICE_FACULTY_VIEWS = new Set([FACULTY_VIEW, FACULTY_PROGRESS_VIEW, ACTION_PLANS_VIEW])

function isOfficeFacultyView(view) {
  return OFFICE_FACULTY_VIEWS.has(view)
}

export { ACTION_PLANS_VIEW, FACULTY_PROGRESS_VIEW, FACULTY_VIEW, isOfficeFacultyView }
