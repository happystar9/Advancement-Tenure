import { formatRoleLabel } from '../role/format-role-label.js'
import { ROLE_LABELS } from './sidebar-config.js'

function roleText(roleName, fallback = roleName ? formatRoleLabel(roleName) : '') {
  return ROLE_LABELS[roleName] || fallback
}

export default roleText
