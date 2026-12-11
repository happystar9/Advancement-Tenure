import { useQueryClient } from '@tanstack/react-query'
import { useEffect, useLayoutEffect } from 'react'
import { useLocation, useNavigationType } from 'react-router-dom'

import { FET_ROLES } from '../../lib/login/role-path.js'
import useAuthMe from '../login/use-auth-me.js'
import { applyActing, isSessionPerson, sameActing } from '../../lib/masquerade/masquerade-acting.js'
import { writeMasqueradeSession } from '../../lib/masquerade/masquerade-session.js'

function useMasqueradeTrail(masqueradeSession, setMasqueradeSession, refs, switchRole) {
  const { isExiting: isExitingRef, isSwitching: isSwitchingRef } = refs
  const location = useLocation()
  const navigationType = useNavigationType()
  const queryClient = useQueryClient()
  const me = useAuthMe()
  const acting = location.state?.masqueradeActing

  useLayoutEffect(() => {
    if (navigationType !== 'POP' || !masqueradeSession || isExitingRef.current || isSwitchingRef.current) {
      return
    }

    if (!acting?.roleName || acting.roleName === 'admin' || sameActing(me.data, acting)) {
      return
    }

    if (!isSessionPerson(masqueradeSession, acting)) {
      return
    }

    applyActing(queryClient, acting)
    switchRole(acting.roleName, null, {
      facultyId: acting.facultyId,
      staffId: acting.staffId,
      reviewId: acting.reviewId,
      dossierId: acting.dossierId,
    }).catch(() => {})
  }, [acting, isExitingRef, isSwitchingRef, masqueradeSession, me.data, navigationType, queryClient, switchRole])

  useEffect(() => {
    const roleName = me.data?.activeRole

    if (!masqueradeSession || isExitingRef.current || isSwitchingRef.current) {
      return
    }

    if (!roleName || roleName === 'admin' || FET_ROLES.has(roleName) || roleName === masqueradeSession.roleName) {
      return
    }

    const nextSession = {
      ...masqueradeSession,
      roleName,
    }

    writeMasqueradeSession(nextSession)
    setMasqueradeSession(nextSession)
  }, [isExitingRef, isSwitchingRef, masqueradeSession, me.data?.activeRole, setMasqueradeSession])
}

export default useMasqueradeTrail
