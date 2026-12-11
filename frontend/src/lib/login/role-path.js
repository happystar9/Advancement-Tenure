function pathForRole(roleName, me) {
  if (roleName === 'faculty_member' && me?.facultyId) {
    return '/facultylandingpage'
  }

  return '/home'
}

const FET_ROLES = new Set(['fet_member', 'fet_lead'])

function isFetRole(roleName) {
  return FET_ROLES.has(roleName)
}

const HIDDEN_PARAMS = [
  'homeRole',
  'role',
  'roleName',
  'facultyId',
  'staffId',
  'reviewId',
  'dossierId',
  'pastReviewId',
]

const HOME_HIDDEN_EXTRA = ['actorStaffId']

function stripHiddenParams(searchParams, extra = []) {
  const next = new URLSearchParams(searchParams)

  for (const key of [...HIDDEN_PARAMS, ...extra]) {
    next.delete(key)
  }

  return next
}

function homePath(searchParams) {
  const query = stripHiddenParams(searchParams, HOME_HIDDEN_EXTRA).toString()

  return query ? `/home?${query}` : '/home'
}

function cleanSearchPath(pathname, searchParams) {
  const current = new URLSearchParams(searchParams)
  const hasHiddenKey = [...HIDDEN_PARAMS, ...HOME_HIDDEN_EXTRA].some((key) => current.has(key))

  if (!hasHiddenKey) {
    return ''
  }

  const query = stripHiddenParams(current, HOME_HIDDEN_EXTRA).toString()

  return query ? `${pathname}?${query}` : pathname
}

export { FET_ROLES, HIDDEN_PARAMS, cleanSearchPath, homePath, isFetRole, pathForRole, stripHiddenParams }
export default pathForRole
