import { useQuery } from '@tanstack/react-query'
import { fetchRecommendationLetter } from '../../../api/recommendation-letter.js'
import useReviewQueryWrites from '../shared/use-review-query-writes.js'
import createLetterActions from './create-letter-actions.js'
import { toLetterView } from '../../../lib/fet-forms/letter/recommendation-letter.js'

function useRecommendationLetter(reviewId, viewer) {
  const query = useQuery({
    queryKey: ['recommendation-letter', reviewId],
    queryFn: () => fetchRecommendationLetter(reviewId),
    enabled: Boolean(reviewId),
  })
  const letter = toLetterView(query.data ?? null)

  const { run, runWithResponse, actionError, clearActionError } = useReviewQueryWrites({
    keys: [
      ['recommendation-letter', reviewId],
      ['letter-responses', reviewId],
      ['table-data'],
      ['fet-teams'],
    ],
    responseKey: ['recommendation-letter', reviewId],
  })
  const actions = createLetterActions({ reviewId, viewer, run, runWithResponse })

  return {
    ...letter,
    isLoading: Boolean(reviewId) && query.isPending,
    hasError: query.isError,
    actionError,
    ...actions,
    clearActionError,
  }
}

export default useRecommendationLetter
