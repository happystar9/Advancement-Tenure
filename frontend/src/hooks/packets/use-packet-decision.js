import { useMutation, useQueryClient } from '@tanstack/react-query'
import { recordPacketRecommendation } from '../../api/packet-decisions.js'

function usePacketDecision(roleName, reviewId, viewer) {
  const client = useQueryClient()

  return useMutation({
    mutationFn: (isAgreed) => recordPacketRecommendation(roleName, reviewId, isAgreed, viewer),
    onSuccess: () => client.invalidateQueries({ queryKey: ['table-data'] }),
  })
}

export default usePacketDecision
