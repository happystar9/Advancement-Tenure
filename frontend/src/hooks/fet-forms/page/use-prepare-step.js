import { useState } from 'react'
import { useQueryClient } from '@tanstack/react-query'
import { savePrepareStep } from '../../../api/dossier-reviewed.js'

const PREPARE_STEPS = {
  faculty: 'observations',
  'prepare-comprehensive': 'comprehensive',
}

function rosterMember(team, facultyId) {
  const id = String(facultyId ?? '')

  if (!id) {
    return null
  }

  return (team?.roster ?? []).find((member) => String(member.id) === id) ?? null
}

function isStepPrepared(member, tileId) {
  if (tileId === 'prepare-comprehensive') {
    return Boolean(member?.hasPreparedComprehensive)
  }

  return Boolean(member?.hasReviewedDossier)
}

function usePrepareStep({ reviewId, viewer, team }) {
  const queryClient = useQueryClient()
  const [isSaving, setIsSaving] = useState(false)
  const [actionError, setActionError] = useState('')
  const member = rosterMember(team, viewer?.facultyId)

  async function markPrepared(tileId) {
    const step = PREPARE_STEPS[tileId]

    if (!reviewId || !step || isStepPrepared(member, tileId)) {
      return null
    }

    setActionError('')
    setIsSaving(true)

    try {
      const payload = await savePrepareStep(reviewId, { step }, viewer)

      await queryClient.invalidateQueries({ queryKey: ['fet-teams'] })

      return payload
    } catch (failure) {
      setActionError(failure.message || 'Could not save this preparation step.')
      throw failure
    } finally {
      setIsSaving(false)
    }
  }

  return {
    isSaving,
    actionError,
    markPrepared,
    hasPreparedObservations: Boolean(member?.hasReviewedDossier),
    hasPreparedComprehensive: Boolean(member?.hasPreparedComprehensive),
  }
}

export default usePrepareStep
