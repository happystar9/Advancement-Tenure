const ACCESS_ROLE_OPTIONS = [
  { value: 'department_chair', label: 'Department Chair' },
  { value: 'division_dean', label: 'Division Dean' },
  { value: 'atc', label: 'A&T Committee' },
  { value: 'provost', label: 'Provost' },
  { value: 'president', label: 'President' },
  { value: 'board_of_trustees', label: 'Board of Trustees' },
  { value: 'admin', label: 'Admin' },
]

const PLACE_KINDS = {
  department_chair: { key: 'departments', noun: 'department' },
  division_dean: { key: 'divisions', noun: 'division' },
}

function isOfficeRole(role) {
  return Boolean(PLACE_KINDS[role])
}

function accessRoleLabel(role) {
  return ACCESS_ROLE_OPTIONS.find((option) => option.value === role)?.label ?? role
}

function bannerPlaces(value) {
  return (value ?? '').split(';').map((place) => place.trim()).filter(Boolean)
}

const EMPTY_NEW_STAFF = { firstName: '', lastName: '', email: '' }

function isNewStaffComplete(person) {
  return Boolean(person.firstName.trim() && person.lastName.trim() && person.email.trim())
}

export {
  ACCESS_ROLE_OPTIONS,
  EMPTY_NEW_STAFF,
  PLACE_KINDS,
  accessRoleLabel,
  bannerPlaces,
  isNewStaffComplete,
  isOfficeRole,
}
