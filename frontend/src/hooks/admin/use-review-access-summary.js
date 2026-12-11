import { useQuery } from '@tanstack/react-query'
import { fetchReviewAccess } from '../../api/review-access.js'

function useReviewAccessSummary() {
  return useQuery({
    queryKey: ['review-access'],
    queryFn: fetchReviewAccess,
    select: (data) => data.summary,
  })
}

export default useReviewAccessSummary
