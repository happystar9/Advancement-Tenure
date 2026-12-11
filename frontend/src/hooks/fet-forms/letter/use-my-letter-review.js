import { useQuery } from '@tanstack/react-query'
import { fetchMyLetterReview } from '../../../api/letter-responses.js'

function useMyLetterReview(viewer) {
  const query = useQuery({
    queryKey: ['my-letter-review', viewer?.facultyId],
    queryFn: () => fetchMyLetterReview(viewer),
    enabled: Boolean(viewer?.facultyId),
  })

  return {
    reviewId: query.data?.reviewId ? String(query.data.reviewId) : '',
    reviewType: query.data?.reviewType || '',
    targetRank: query.data?.targetRank || '',
    isLoading: Boolean(viewer?.facultyId) && query.isPending,
    hasError: query.isError,
    hasReview: Boolean(query.data?.reviewId),
  }
}

export default useMyLetterReview
