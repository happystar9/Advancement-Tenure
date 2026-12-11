import { Navigate, Outlet, useLocation, useSearchParams } from 'react-router-dom'
import Sidebar from '../components/sidebar/sidebar.jsx'
import useAuthMe from '../hooks/login/use-auth-me.js'
import useNavigationAudit from '../hooks/login/use-navigation-audit.js'
import { cleanSearchPath } from '../lib/login/role-path.js'

function RoleLayout() {
  const me = useAuthMe()
  const { pathname } = useLocation()
  const [searchParams] = useSearchParams()
  const cleaned = cleanSearchPath(pathname, searchParams)

  useNavigationAudit()

  if (cleaned) {
    return <Navigate to={cleaned} replace />
  }

  if (!me.data) {
    return null
  }

  return (
    <Sidebar role={me.data.activeRole}>
      <Outlet />
    </Sidebar>
  )
}

export default RoleLayout
