import { useEffect, useRef } from 'react'
import { useLocation } from 'react-router-dom'
import { logPageView } from '../../api/audit-logs.js'
import useViewer from '../login/use-viewer.js'

function useTabAudit(tabId, title, options = {}) {
  const location = useLocation()
  const viewer = useViewer()
  const lastViewerKey = useRef('')
  const lastTabKey = useRef('')
  const roleName = viewer.roleName
  const facultyId = viewer.facultyId
  const staffId = viewer.staffId
  const shouldSkipFirst = options.shouldSkipFirst !== false

  useEffect(() => {
    if (!tabId || !title || !roleName || (!facultyId && !staffId)) {
      return
    }

    const viewerKey = `${roleName}:${facultyId ?? ''}:${staffId ?? ''}`
    const tabKey = `${tabId}:${title}`

    if (shouldSkipFirst && lastViewerKey.current !== viewerKey) {
      lastViewerKey.current = viewerKey
      lastTabKey.current = tabKey
      return
    }

    lastViewerKey.current = viewerKey

    if (lastTabKey.current === tabKey) {
      return
    }

    lastTabKey.current = tabKey

    const path = `${location.pathname}${location.search}`

    logPageView(
      { roleName, facultyId, staffId },
      { kind: 'tab', path, label: title },
    ).catch(() => {})
  }, [tabId, title, shouldSkipFirst, location.pathname, location.search, roleName, facultyId, staffId])
}

export default useTabAudit
