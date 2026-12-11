import { useEffect, useRef, useState } from 'react'
import { useNavigate, useSearchParams } from 'react-router-dom'
import { takePendingLink } from '../lib/email-link/email-link.js'
import pathForRole from '../lib/login/role-path.js'
import useAuthMe from '../hooks/login/use-auth-me.js'
import useLoginAudit from '../hooks/login/use-login-audit.js'
import useSwitchRole from '../hooks/login/use-switch-role.js'

function isSignedOut(error) {
  return error?.message === 'Authentication required'
}

function signIn() {
  window.location.assign('/api/auth/login')
}

function signOut() {
  window.location.assign('/api/auth/logout')
}

function LoginPage() {
  const navigate = useNavigate()
  const [searchParams] = useSearchParams()
  const me = useAuthMe()
  const switchRole = useSwitchRole()
  const { recordLogin } = useLoginAudit()
  const didRedirect = useRef(false)
  const [switchError, setSwitchError] = useState('')
  const roles = me.data?.allowedRoles ?? []
  const signInError = searchParams.get('error')

  useEffect(() => {
    const allowedRoles = me.data?.allowedRoles ?? []

    if (didRedirect.current || !me.data || allowedRoles.length === 0) {
      return
    }

    const path = takePendingLink() || me.data.landingPath || pathForRole(allowedRoles[0], me.data)

    didRedirect.current = true
    switchRole(allowedRoles[0], null, { reviewId: null, dossierId: null })
      .then(() => recordLogin(
        {
          roleName: allowedRoles[0],
          facultyId: me.data.facultyId,
          staffId: me.data.staffId,
        },
        path,
      ))
      .then(() => navigate(path))
      .catch((error) => {
        setSwitchError(error?.message || 'Could not open that role')
      })
  }, [me.data, navigate, recordLogin, switchRole])

  if (me.isLoading) {
    return (
      <div className="flex min-h-svh items-center justify-center bg-gray-50 px-6 py-16">
        <p className="text-sm text-gray-600">Loading...</p>
      </div>
    )
  }

  if (me.isError && !isSignedOut(me.error)) {
    return (
      <div className="flex min-h-svh items-center justify-center bg-gray-50 px-6 py-16">
        <div className="w-full max-w-sm rounded-2xl bg-white p-8 shadow-sm ring-1 ring-badger-100">
          <h2 className="mb-3 text-xl font-medium text-badger-800">Account not provisioned</h2>
          <p className="mb-5 text-sm text-gray-600">
            {me.error?.message || 'Your account is not provisioned for this application.'}
          </p>
          <button
            type="button"
            onClick={signOut}
            className="cursor-pointer rounded-lg bg-orange-500 px-4 py-2.5 text-sm font-semibold text-white transition hover:bg-orange-400"
          >
            Sign out
          </button>
        </div>
      </div>
    )
  }

  if (roles.length > 0) {
    return (
      <div className="flex min-h-svh items-center justify-center bg-gray-50 px-6 py-16">
        <p className="text-sm text-gray-600">{switchError || 'Signing in...'}</p>
      </div>
    )
  }

  return (
    <div className="flex min-h-svh items-center justify-center bg-gray-50 px-6 py-16">
      <div className="w-full max-w-sm">
        <div className="rounded-2xl bg-white p-8 shadow-sm ring-1 ring-badger-100">
          <h2 className="mb-6 text-xl font-medium text-badger-800">Sign in</h2>
          <p className="mb-5 text-sm text-gray-600">Use your college account to continue.</p>
          {signInError ? <p className="mb-5 text-sm text-gray-600">{signInError}</p> : null}
          <button
            type="button"
            onClick={signIn}
            className="mt-1 w-full cursor-pointer rounded-lg bg-orange-500 px-4 py-2.5 text-sm font-semibold text-white transition hover:bg-orange-400 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-orange-500"
          >
            Sign in
          </button>
        </div>
      </div>
    </div>
  )
}

export default LoginPage
