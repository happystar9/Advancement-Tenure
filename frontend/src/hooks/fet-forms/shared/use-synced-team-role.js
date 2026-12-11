import { useEffect } from 'react'
import { reviewRoleForTeam } from '../../../lib/fet-forms/shared/can-edit-review-forms.js'
import useSwitchRole from '../../login/use-switch-role.js'
import { FET_ROLES } from '../../../lib/login/role-path.js'

function useSyncedTeamRole(roleName, team, facultyId) {
  const reviewRole = reviewRoleForTeam(roleName, team, facultyId)
  const switchRole = useSwitchRole()

  useEffect(() => {
    if (!reviewRole || reviewRole === roleName || !FET_ROLES.has(reviewRole)) {
      return
    }

    switchRole(reviewRole).catch(() => {})
  }, [reviewRole, roleName, switchRole])

  return reviewRole
}

export default useSyncedTeamRole
