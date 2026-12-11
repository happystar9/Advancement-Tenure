import { useRef, useState } from 'react'
import { useNavigate } from 'react-router-dom'

import useSwitchRole from './login/use-switch-role.js'
import { readMasqueradeSession } from '../lib/masquerade/masquerade-session.js'
import useHistoryFloorGuard from './masquerade/use-history-floor-guard.js'
import useMasqueradeEvent from './masquerade/use-masquerade-event.js'
import useMasqueradeTrail from './masquerade/use-masquerade-trail.js'
import useReturnToAdmin from './masquerade/use-return-to-admin.js'
import useStartMasquerade from './masquerade/use-start-masquerade.js'
import useToast from './use-toast.js'

function useMasquerade() {
  const navigate = useNavigate()
  const switchRole = useSwitchRole()
  const showToast = useToast()
  const startToken = useRef(0)
  const isExiting = useRef(false)
  const isSwitching = useRef(false)
  const restoreTimer = useRef(0)
  const [masqueradeSession, setMasqueradeSession] = useState(readMasqueradeSession)
  const historyFloor = masqueradeSession?.historyFloor

  useMasqueradeTrail(masqueradeSession, setMasqueradeSession, { isExiting, isSwitching }, switchRole)

  const startMasquerade = useStartMasquerade(switchRole, { startToken, isExiting, isSwitching }, setMasqueradeSession)

  const returnToAdmin = useReturnToAdmin(
    masqueradeSession,
    setMasqueradeSession,
    { isExiting, startToken, restoreTimer },
    { navigate, showToast, switchRole },
  )

  useHistoryFloorGuard(historyFloor, isExiting, restoreTimer)

  useMasqueradeEvent(startMasquerade)

  return {
    masqueradeSession,
    returnToAdmin,
  }
}

export default useMasquerade
