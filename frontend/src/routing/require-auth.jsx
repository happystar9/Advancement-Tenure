import { Navigate, Outlet, useLocation } from 'react-router-dom'
import useAuthMe from '../hooks/login/use-auth-me.js'
import { isEmailLink, savePendingLink } from '../lib/email-link/email-link.js'

function RequireAuth() {
  const me = useAuthMe()
  const { pathname, search } = useLocation()

  if (me.isLoading) {
    return (
      <div className="flex min-h-svh items-center justify-center bg-gray-50 px-6 py-16">
        <p className="text-sm text-gray-600">Loading...</p>
      </div>
    )
  }

  if (!me.data) {
    // A link from an email is opened again after sign-in instead of the default page.
    if (isEmailLink(pathname)) {
      savePendingLink(`${pathname}${search}`)
    }

    return <Navigate to="/login" replace />
  }

  return <Outlet />
}

export default RequireAuth
