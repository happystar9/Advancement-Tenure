import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import {
  fetchReviewAccess,
  grantReviewAccess,
  retryReviewAccess,
  revokeReviewAccess,
  revokeReviewAccessBulk,
} from '../../api/review-access.js'

function useReviewAccess() {
  const client = useQueryClient()
  const access = useQuery({
    queryKey: ['review-access'],
    queryFn: fetchReviewAccess,
    refetchInterval: 15000,
  })
  const grant = useMutation({
    mutationFn: ({ reviewId, memberIds, months }) => grantReviewAccess(reviewId, memberIds, months),
    onSuccess: () => client.invalidateQueries({ queryKey: ['review-access'] }),
  })
  const revoke = useMutation({
    mutationFn: ({ reviewId, memberIds }) => revokeReviewAccess(reviewId, memberIds),
    onSuccess: () => client.invalidateQueries({ queryKey: ['review-access'] }),
  })
  const retry = useMutation({
    mutationFn: ({ reviewId }) => retryReviewAccess(reviewId),
    onSettled: () => client.invalidateQueries({ queryKey: ['review-access'] }),
  })
  const revokeMany = useMutation({
    mutationFn: ({ reviewIds }) => revokeReviewAccessBulk(reviewIds),
    onSettled: () => client.invalidateQueries({ queryKey: ['review-access'] }),
  })

  return { access, grant, revoke, retry, revokeMany }
}

export default useReviewAccess
