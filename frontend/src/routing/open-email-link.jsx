import { useEffect, useRef } from 'react'
import { useNavigate, useSearchParams } from 'react-router-dom'
import useSwitchRole from '../hooks/login/use-switch-role.js'
import { readEmailLink } from '../lib/email-link/email-link.js'

// Opens a link from an email: switches to the role and review it names, then shows its page.
// If the person cannot act in that role, the page opens in whatever role they are in now.
function OpenEmailLink() {
  const [searchParams] = useSearchParams()
  const navigate = useNavigate()
  const switchRole = useSwitchRole()
  const hasStarted = useRef(false)

  useEffect(() => {
    if (hasStarted.current) {
      return
    }

    hasStarted.current = true
    const link = readEmailLink(searchParams)

    async function open() {
      if (!link.roleName) {
        navigate(link.path, { replace: true })
        return
      }

      try {
        await switchRole(link.roleName, link.path, { reviewId: link.reviewId, replaceHistory: true })
      } catch {
        navigate(link.path, { replace: true })
      }
    }

    open()
  }, [navigate, searchParams, switchRole])

  return (
    <div className="flex min-h-svh items-center justify-center bg-gray-50 px-6 py-16">
      <p className="text-sm text-gray-600">Opening...</p>
    </div>
  )
}

export default OpenEmailLink
