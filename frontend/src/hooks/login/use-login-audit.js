import { useEffect } from 'react'
import { logPageView } from '../../api/audit-logs.js'
import { rememberNavigation, resetNavigationAudit } from '../../lib/login/navigation-audit-key.js'

function useLoginAudit() {
  useEffect(() => {
    resetNavigationAudit()
  }, [])

  async function recordLogin(viewer, path) {
    try {
      await logPageView(viewer, { kind: 'login', path })
      rememberNavigation(viewer, path)
    } catch {
      return
    }
  }

  return { recordLogin }
}

export default useLoginAudit
