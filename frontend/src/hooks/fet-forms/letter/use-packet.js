import { useState } from 'react'
import { useQuery, useQueryClient } from '@tanstack/react-query'
import { fetchPacket, submitPacket } from '../../../api/recommendation-letter.js'

function usePacket(reviewId, viewer) {
  const queryClient = useQueryClient()
  const [isSaving, setIsSaving] = useState(false)
  const [error, setError] = useState('')
  const query = useQuery({
    queryKey: ['fet-packet', reviewId],
    queryFn: () => fetchPacket(reviewId),
    enabled: Boolean(reviewId),
  })

  async function submit() {
    setIsSaving(true)
    setError('')

    try {
      await submitPacket(reviewId, viewer)
      await queryClient.invalidateQueries({ queryKey: ['fet-packet', reviewId] })
      await queryClient.invalidateQueries({ queryKey: ['table-data'] })

      return true
    } catch (submitError) {
      setError(submitError.message || 'Could not submit the packet')

      return false
    } finally {
      setIsSaving(false)
    }
  }

  function clearError() {
    setError('')
  }

  return {
    packet: query.data ?? null,
    isSubmitted: Boolean(query.data?.isSubmitted),
    submit,
    isSaving,
    error,
    clearError,
  }
}

export default usePacket
