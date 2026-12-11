import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import {
  deleteReviewSynopsis,
  fetchReviewSynopsis,
  saveReviewSynopsisText,
  uploadReviewSynopsis,
} from '../../api/review-synopsis.js'

function useReviewSynopsis(reviewId, viewer, isEnabled = true) {
  const queryClient = useQueryClient()
  const queryKey = ['review-synopsis', reviewId]
  const synopsis = useQuery({
    queryKey,
    queryFn: () => fetchReviewSynopsis(reviewId, viewer),
    enabled: Boolean(reviewId) && isEnabled,
  })

  function refresh() {
    return queryClient.invalidateQueries({ queryKey })
  }

  function refreshWithTables() {
    queryClient.invalidateQueries({ queryKey: ['table-data'] })
    return refresh()
  }

  const upload = useMutation({
    mutationFn: (file) => uploadReviewSynopsis(reviewId, file, viewer),
    onSuccess: refreshWithTables,
  })
  const remove = useMutation({
    mutationFn: () => deleteReviewSynopsis(reviewId, viewer),
    onSuccess: refreshWithTables,
  })
  const saveText = useMutation({
    mutationFn: (text) => saveReviewSynopsisText(reviewId, text, viewer),
    onSuccess: refreshWithTables,
  })

  return {
    file: synopsis.data?.file ?? null,
    text: synopsis.data?.text ?? '',
    isLoading: synopsis.isPending && Boolean(reviewId) && isEnabled,
    hasError: synopsis.isError,
    upload,
    remove,
    saveText,
  }
}

export default useReviewSynopsis
