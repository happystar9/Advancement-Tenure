import { Navigate, useLocation } from 'react-router-dom'
import { stripHiddenParams } from '../lib/login/role-path.js'

function LegacyRoleRedirect() {
  const { pathname, search } = useLocation()
  const params = stripHiddenParams(search)

  let next = '/home'

  if (pathname.endsWith('/course-observations')) {
    next = '/course-observations'
  } else if (pathname.endsWith('/comprehensive-review')) {
    next = '/comprehensive-review'
  } else if (pathname.endsWith('/review-faculty')) {
    next = '/review-faculty'
  }

  const query = params.toString()

  return <Navigate to={query ? `${next}?${query}` : next} replace />
}

export default LegacyRoleRedirect
