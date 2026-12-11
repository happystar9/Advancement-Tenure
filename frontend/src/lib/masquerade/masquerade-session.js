import { historyIndex } from '../masquerade-history.js'

const MASQUERADE_KEY = 'snow-masquerade'

function signedInStaffId() {
  return sessionStorage.getItem('snow-signed-in-staff') || null
}

function readMasqueradeSession() {
  try {
    return JSON.parse(sessionStorage.getItem(MASQUERADE_KEY))
  } catch {
    return null
  }
}

function writeMasqueradeSession(session) {
  sessionStorage.setItem(MASQUERADE_KEY, JSON.stringify(session))
}

function removeMasqueradeSession() {
  sessionStorage.removeItem(MASQUERADE_KEY)
}

// Switching straight to another person keeps where the first masquerade started, so Return to Admin
// still goes back to the admin page.
function buildMasqueradeSession(node, actorStaffId, previous = null) {
  return {
    label: node.label,
    adminName: previous?.adminName || sessionStorage.getItem('snow-signed-in-name') || 'Admin',
    facultyId: node.facultyId ?? null,
    staffId: node.staffId ?? null,
    roleName: node.roleName ?? null,
    roleNames: node.roleNames ?? [],
    actorStaffId: previous?.actorStaffId || actorStaffId || null,
    returnTo: previous?.returnTo || '/home',
    historyFloor: typeof previous?.historyFloor === 'number' ? previous.historyFloor : historyIndex(),
  }
}

export {
  buildMasqueradeSession,
  readMasqueradeSession,
  removeMasqueradeSession,
  signedInStaffId,
  writeMasqueradeSession,
}
