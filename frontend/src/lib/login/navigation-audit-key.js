let lastNavigationKey = ''

function navigationAuditKey(viewer = {}, path) {
  const roleName = viewer.roleName ?? ''
  const facultyId = viewer.facultyId ?? ''
  const staffId = viewer.staffId ?? ''

  return `${roleName}:${facultyId}:${staffId}:${path}`
}

function rememberNavigation(viewer, path) {
  lastNavigationKey = navigationAuditKey(viewer, path)
}

function shouldRecordNavigation(viewer, path) {
  const key = navigationAuditKey(viewer, path)

  if (lastNavigationKey === key) {
    return false
  }

  lastNavigationKey = key

  return true
}

function resetNavigationAudit() {
  lastNavigationKey = ''
}

export {
  navigationAuditKey,
  rememberNavigation,
  resetNavigationAudit,
  shouldRecordNavigation,
}
