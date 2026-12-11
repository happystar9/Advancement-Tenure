import { useQueryClient } from '@tanstack/react-query'
import { useCallback } from 'react'
import { useNavigate } from 'react-router-dom'
import saveActing from '../../api/auth-role.js'
import { readMasqueradeSession } from '../../lib/masquerade/masquerade-session.js'

function actingValue(extra, key, fallback) {
  if (key in extra) {
    return extra[key]
  }

  return fallback ?? null
}

function masqueradeHistoryState(roleName, extra) {
  const session = readMasqueradeSession()

  if (!session) {
    return null
  }

  return {
    masqueradeActing: {
      roleName: roleName || session.roleName,
      facultyId: actingValue(extra, 'facultyId', session.facultyId),
      staffId: actingValue(extra, 'staffId', session.staffId),
      reviewId: actingValue(extra, 'reviewId', null),
      dossierId: actingValue(extra, 'dossierId', null),
    },
  }
}

function useSwitchRole() {
  const navigate = useNavigate()
  const queryClient = useQueryClient()

  return useCallback(async function switchRole(roleName, path, extra = {}) {
    const body = {}

    if (roleName) {
      body.role = roleName
    }

    if ('facultyId' in extra) {
      body.facultyId = extra.facultyId
    }

    if ('staffId' in extra) {
      body.staffId = extra.staffId
    }

    if ('reviewId' in extra) {
      body.reviewId = extra.reviewId
    }

    if ('dossierId' in extra) {
      body.dossierId = extra.dossierId
    }

    const replaceHistory = extra.replaceHistory === true
    const historyState = masqueradeHistoryState(roleName, extra)
    const saved = await saveActing(body)

    // A lookup sent before the save would answer with the old role and overwrite the new one.
    await queryClient.cancelQueries({ queryKey: ['auth-me'] })

    queryClient.setQueryData(['auth-me'], (current) => {
      if (!current) {
        return current
      }

      return { ...current, ...saved }
    })

    if (path) {
      const options = {}

      if (replaceHistory) {
        options.replace = true
      }

      if (historyState) {
        options.state = historyState
      }

      navigate(path, options)
    }
  }, [navigate, queryClient])
}

export default useSwitchRole
