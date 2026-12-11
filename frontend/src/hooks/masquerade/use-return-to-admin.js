import { useCallback } from 'react'

import { leaveMasquerade } from '../../lib/masquerade-history.js'
import { removeMasqueradeSession } from '../../lib/masquerade/masquerade-session.js'

function useReturnToAdmin(masqueradeSession, setMasqueradeSession, refs, actions) {
  const { isExiting: isExitingRef, startToken: startTokenRef, restoreTimer: restoreTimerRef } = refs
  const { navigate, showToast, switchRole } = actions

  return useCallback(async () => {
    const floor = masqueradeSession?.historyFloor
    const returnTo = masqueradeSession?.returnTo || '/home'

    function clearMasqueradeSession() {
      removeMasqueradeSession()
      setMasqueradeSession(null)
    }

    isExitingRef.current = true
    startTokenRef.current += 1
    window.clearTimeout(restoreTimerRef.current)

    try {
      await leaveMasquerade(switchRole, navigate, floor, returnTo, clearMasqueradeSession)
    } catch (error) {
      isExitingRef.current = false
      showToast(error?.message || 'Could not return to admin', 'error')
    }
  }, [isExitingRef, masqueradeSession, navigate, restoreTimerRef, setMasqueradeSession, showToast, startTokenRef, switchRole])
}

export default useReturnToAdmin
