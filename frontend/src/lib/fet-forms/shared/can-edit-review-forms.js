import { FET_ROLES } from '../../login/role-path.js'

export function reviewRoleForTeam(roleName, team, facultyId) {
  if (!FET_ROLES.has(roleName)) {
    return roleName
  }

  const assignment = team?.roster?.find((member) => String(member.id) === String(facultyId))

  if (!assignment) {
    return null
  }

  if (assignment.role === 'Lead') {
    return 'fet_lead'
  }

  return assignment.role === 'Member' ? 'fet_member' : null
}
