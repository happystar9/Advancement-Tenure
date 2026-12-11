import { useQuery } from '@tanstack/react-query'
import {
  createReviewObservation,
  deleteObservation,
  deleteObservationEvidence,
  fetchReviewObservations,
  patchObservation,
  submitObservation,
  uploadObservationEvidence,
  uploadObservationFile,
} from '../../../api/observations.js'
import useReviewQueryWrites from '../shared/use-review-query-writes.js'

function useObservations(reviewId, viewer) {
  const query = useQuery({
    queryKey: ['review-observations', reviewId],
    queryFn: () => fetchReviewObservations(reviewId),
    enabled: Boolean(reviewId),
  })
  const { invalidate, refreshAfter } = useReviewQueryWrites({
    keys: [['review-observations', reviewId], ['table-data'], ['fet-teams']],
  })

  async function createDraft(formType) {
    return refreshAfter(() => createReviewObservation(reviewId, viewer, formType))
  }

  async function saveDraft(id, payload) {
    return refreshAfter(() => patchObservation(id, payload, viewer))
  }

  async function submit(id, payload) {
    if (payload) {
      await patchObservation(id, payload, viewer)
    }

    return refreshAfter(() => submitObservation(id, viewer))
  }

  async function uploadFile(id, file, formType) {
    return refreshAfter(() => uploadObservationFile(id, file, viewer, formType))
  }

  async function submitFile(id, file, formType) {
    await uploadObservationFile(id, file, viewer, formType)

    return refreshAfter(() => submitObservation(id, viewer))
  }

  async function addEvidence(id, criterionIndex, file) {
    return refreshAfter(() => uploadObservationEvidence(id, criterionIndex, file, viewer))
  }

  async function removeEvidence(id, evidenceId) {
    return refreshAfter(() => deleteObservationEvidence(id, evidenceId, viewer))
  }

  async function discardDraft(id) {
    await deleteObservation(id, viewer)
    await invalidate()
  }

  return {
    observations: query.data?.observations ?? [],
    canWrite: Boolean(query.data?.canWriteObservation),
    isLoading: Boolean(reviewId) && query.isPending,
    hasError: query.isError,
    createDraft,
    saveDraft,
    submit,
    uploadFile,
    submitFile,
    addEvidence,
    removeEvidence,
    discardDraft,
  }
}

export default useObservations
