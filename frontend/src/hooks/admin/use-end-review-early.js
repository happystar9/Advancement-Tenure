import { useMutation, useQueryClient } from '@tanstack/react-query'
import { endReviewEarly } from '../../api/end-review-early.js'
import invalidateReviewTables from '../table/invalidate-review-tables.js'

function useEndReviewEarly(viewer) {
  const client = useQueryClient()

  return useMutation({
    mutationFn: ({ reviewId, reason }) => endReviewEarly(reviewId, reason, viewer),
    onSuccess: () => invalidateReviewTables(client),
  })
}

export default useEndReviewEarly
