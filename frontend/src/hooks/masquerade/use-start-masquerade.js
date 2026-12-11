import { useCallback } from 'react'

import { logPageView } from '../../api/audit-logs.js'
import { goToHistoryIndex, historyIndex } from '../../lib/masquerade-history.js'
import { masqueradePath } from '../../lib/masquerade/masquerade-acting.js'
import {
  buildMasqueradeSession,
  readMasqueradeSession,
  signedInStaffId,
  writeMasqueradeSession,
} from '../../lib/masquerade/masquerade-session.js'

// Switching from one person to another first steps back to where the masquerade began, so the new person
// replaces that page and Back never lands on the last person's pages under the new name.
async function rewindToFloor(previous) {
  if (typeof previous?.historyFloor === 'number') {
    await goToHistoryIndex(previous.historyFloor)
  }
}

async function switchToPerson(switchRole, node, isCurrentStart, setMasqueradeSession, previous) {
  await rewindToFloor(previous)

  if (!isCurrentStart()) {
    return
  }

  try {
    await switchRole(node.roleName ?? null, masqueradePath(node), {
      facultyId: node.facultyId ?? null,
      staffId: node.staffId ?? null,
      reviewId: node.reviewId ?? null,
      dossierId: null,
      replaceHistory: true,
    })
  } catch {
    return
  }

  if (!isCurrentStart()) {
    return
  }

  const current = readMasqueradeSession()

  if (!current) {
    return
  }

  const nextSession = { ...current, historyFloor: historyIndex() }

  writeMasqueradeSession(nextSession)
  setMasqueradeSession(nextSession)
}

// While the switch is in flight the old person's history and role must not be replayed or saved over the new one.
async function openMasquerade(switchRole, node, isCurrentStart, setMasqueradeSession, previous, isSwitchingRef) {
  try {
    await switchToPerson(switchRole, node, isCurrentStart, setMasqueradeSession, previous)
  } finally {
    if (isCurrentStart()) {
      isSwitchingRef.current = false
    }
  }
}

function useStartMasquerade(switchRole, refs, setMasqueradeSession) {
  const { startToken: startTokenRef, isExiting: isExitingRef, isSwitching: isSwitchingRef } = refs

  return useCallback(
    (node) => {
      const token = startTokenRef.current + 1
      const actorStaffId = signedInStaffId()
      const previous = readMasqueradeSession()

      isExitingRef.current = false
      isSwitchingRef.current = true
      startTokenRef.current = token

      const session = buildMasqueradeSession(node, actorStaffId, previous)

      writeMasqueradeSession(session)
      setMasqueradeSession(session)
      logPageView(
        { roleName: 'admin', staffId: actorStaffId },
        { kind: 'navigation', path: `/masquerade/${node.roleName}/${node.label}` },
      ).catch(() => {})

      const isCurrentStart = () => token === startTokenRef.current

      openMasquerade(switchRole, node, isCurrentStart, setMasqueradeSession, previous, isSwitchingRef)
    },
    [isExitingRef, isSwitchingRef, setMasqueradeSession, startTokenRef, switchRole],
  )
}

export default useStartMasquerade
