import { useQuery, useQueryClient } from '@tanstack/react-query'
import {
  fetchLetterResponses,
  removeLetterResponseFile,
  saveLetterResponse,
  submitLetterResponse,
  uploadLetterResponseFile,
} from '../../../api/letter-responses.js'
import useToast from '../../use-toast.js'
import useReviewQueryWrites from '../shared/use-review-query-writes.js'
import { toLetterResponsesView } from '../../../lib/fet-forms/letter/letter-response.js'

function useLetterResponses(reviewId, viewer) {
  const showToast = useToast()
  const queryClient = useQueryClient()
  const query = useQuery({
    queryKey: ['letter-responses', reviewId],
    queryFn: () => fetchLetterResponses(reviewId, viewer),
    enabled: Boolean(reviewId),
    staleTime: 0,
    refetchOnMount: 'always',
    refetchOnWindowFocus: true,
  })
  const view = toLetterResponsesView(query.data ?? null)

  const { run, actionError, clearActionError } = useReviewQueryWrites({
    keys: [
      ['letter-responses', reviewId],
      ['recommendation-letter', reviewId],
      ['table-data'],
      ['fet-teams'],
    ],
  })

  async function runAction(write, fallback, nextNotice) {
    const payload = await run(write, fallback)

    if (nextNotice) {
      showToast?.(nextNotice)
    }

    return payload
  }

  async function saveDraft(content) {
    return runAction(
      () => saveLetterResponse(reviewId, content, viewer),
      'Could not save your response.',
      'Draft saved.',
    )
  }

  async function autosaveDraft(content) {
    const payload = await saveLetterResponse(reviewId, content, viewer)

    queryClient.setQueryData(['letter-responses', reviewId], payload)

    return payload
  }

  async function submit(content) {
    return runAction(
      () => submitLetterResponse(reviewId, content, viewer),
      'Could not submit your response.',
      'Response submitted.',
    )
  }

  async function uploadFile(file) {
    return runAction(
      () => uploadLetterResponseFile(reviewId, file, viewer),
      'Could not attach the file.',
    )
  }

  async function removeFile(docId) {
    return runAction(
      () => removeLetterResponseFile(reviewId, docId, viewer),
      'Could not remove the file.',
    )
  }

  return {
    ...view,
    isLoading: Boolean(reviewId) && query.isPending,
    hasError: query.isError,
    actionError,
    saveDraft,
    autosaveDraft,
    submit,
    uploadFile,
    removeFile,
    startEdit: clearActionError,
  }
}

export default useLetterResponses
