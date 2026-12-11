const FACULTY_ACTING_ROLES = new Set(['faculty_member', 'department_chair', 'division_dean', 'atc'])

// Admin has no view to masquerade into, so it never becomes a tab.
const HIDDEN_TAB_ROLES = new Set(['admin'])

// The masqueraded person's tabs match their own login: every role they hold, plus FET tabs for faculty-based roles.
// FET tabs only list teams the masqueraded person is on, so every faculty-based role can include them.
function masqueradeTabRoles(activeRole, roleNames = []) {
  const roles = [...new Set([activeRole, ...roleNames])]
    .filter((name) => name && (name === activeRole || !HIDDEN_TAB_ROLES.has(name)))

  if (roles.some((name) => FACULTY_ACTING_ROLES.has(name)) && !roles.includes('fet_lead')) {
    roles.push('fet_lead')
  }

  return roles
}

export default masqueradeTabRoles
