import { useEffect } from 'react'

import { historyIndex } from '../../lib/masquerade-history.js'

function useHistoryFloorGuard(historyFloor, isExitingRef, restoreTimerRef) {
  useEffect(() => {
    if (typeof historyFloor !== 'number') {
      return undefined
    }

    function keepInsideMasquerade(event) {
      if (isExitingRef.current) {
        return
      }

      const idx = historyIndex()

      if (idx >= historyFloor) {
        return
      }

      event.stopImmediatePropagation()
      window.clearTimeout(restoreTimerRef.current)
      restoreTimerRef.current = window.setTimeout(() => {
        window.history.go(historyFloor - idx)
      }, 0)
    }

    window.addEventListener('popstate', keepInsideMasquerade, true)

    return () => {
      window.clearTimeout(restoreTimerRef.current)
      window.removeEventListener('popstate', keepInsideMasquerade, true)
    }
  }, [historyFloor, isExitingRef, restoreTimerRef])
}

export default useHistoryFloorGuard
