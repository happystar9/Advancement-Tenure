import { useMutation, useQueryClient } from '@tanstack/react-query'
import { changeStepDueDate } from '../../api/review-due-dates.js'
import invalidateReviewTables from '../table/invalidate-review-tables.js'

// Saves several step due dates for one review at once, e.g. responses and packet together.
function useStepDueDateChanges(reviewId, viewer) {
  const client = useQueryClient()

  return useMutation({
    mutationFn: (changes) => Promise.all(changes.map((change) =>
      changeStepDueDate(reviewId, change.stepId, change.dueExtendedTo, viewer))),
    onSuccess: () => invalidateReviewTables(client, [['letter-responses', reviewId]]),
  })
}

export default useStepDueDateChanges
