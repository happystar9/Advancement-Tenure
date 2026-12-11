import { useState } from 'react'
import { useMutation, useQueryClient } from '@tanstack/react-query'
import { recordPacketRecommendation } from '../../api/packet-decisions.js'

// One packet at a time, so a failure on one packet does not stop the rest.
async function recordEachPacket({ roleName, reviewIds, isRecommended, viewer, onPacketDone }) {
  const failedIds = []

  for (const reviewId of reviewIds) {
    try {
      await recordPacketRecommendation(roleName, reviewId, isRecommended, viewer)
    } catch {
      failedIds.push(reviewId)
    }

    onPacketDone()
  }

  return { recordedCount: reviewIds.length - failedIds.length, failedIds }
}

function usePacketRecommendations(roleName, viewer) {
  const client = useQueryClient()
  const [doneCount, setDoneCount] = useState(0)

  const mutation = useMutation({
    mutationFn: ({ reviewIds, isRecommended }) => {
      setDoneCount(0)

      return recordEachPacket({
        roleName,
        reviewIds,
        isRecommended,
        viewer,
        onPacketDone: () => setDoneCount((count) => count + 1),
      })
    },
    onSettled: () => client.invalidateQueries({ queryKey: ['table-data'] }),
  })

  return { ...mutation, doneCount }
}

export default usePacketRecommendations
