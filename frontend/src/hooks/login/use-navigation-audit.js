import { useEffect } from 'react'
import { useLocation } from 'react-router-dom'
import { logPageView } from '../../api/audit-logs.js'
import { shouldRecordNavigation } from '../../lib/login/navigation-audit-key.js'
import useViewer from './use-viewer.js'

function useNavigationAudit() {
  const location = useLocation()
  const viewer = useViewer()
  const roleName = viewer.roleName
  const facultyId = viewer.facultyId
  const staffId = viewer.staffId

  useEffect(() => {
    if (!roleName || (!facultyId && !staffId)) {
      return
    }

    const path = `${location.pathname}${location.search}`

    if (!shouldRecordNavigation({ roleName, facultyId, staffId }, path)) {
      return
    }

    logPageView({ roleName, facultyId, staffId }, { kind: 'navigation', path }).catch(() => {})
  }, [location.pathname, location.search, roleName, facultyId, staffId])
}

export default useNavigationAudit
