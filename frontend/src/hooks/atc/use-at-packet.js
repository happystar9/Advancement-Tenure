import { useMutation, useQueryClient } from '@tanstack/react-query'
import { sendPacketToProvost } from '../../api/at-packet.js'
import useToast from '../use-toast.js'
import invalidateReviewTables from '../table/invalidate-review-tables.js'

function useAtPacket(reviewId, viewer) {
  const client = useQueryClient()
  const showToast = useToast()

  function refresh() {
    return invalidateReviewTables(client, [['review-synopsis', reviewId]])
  }

  const send = useMutation({
    mutationFn: (isRecommended) => sendPacketToProvost(reviewId, isRecommended, viewer),
    onSuccess: (result) => {
      if (result?.accessWarning) {
        showToast?.(result.accessWarning, 'error')
      }

      return refresh()
    },
  })

  return {
    send,
    isBusy: send.isPending,
    error: send.error ?? null,
  }
}

export default useAtPacket
