import { useQuery } from '@tanstack/react-query'
import {
  deleteAdditionalComprehensiveReview,
  deleteComprehensiveReviewFile,
  fetchComprehensiveReview,
  reopenComprehensiveReview,
  saveAdditionalComprehensiveReview,
  saveComprehensiveReview,
  saveFormDAcknowledgment,
  submitAdditionalComprehensiveReview,
  submitComprehensiveReview,
  uploadAdditionalComprehensiveReviewFile,
  uploadComprehensiveReviewFile,
} from '../../../api/comprehensive-review.js'
import useReviewQueryWrites from '../shared/use-review-query-writes.js'

function emptyPayload() {
  return {
    record: null,
    additionalReviews: [],
    acknowledgments: [],
    allMembersAcknowledged: false,
  }
}

function permissionFlags(payload) {
  return {
    canWrite: Boolean(payload?.canWriteComprehensive),
    canSubmit: Boolean(payload?.canSubmitComprehensive),
    canWriteAdditional: Boolean(payload?.canWriteAdditionalComprehensive),
    isFet: Boolean(payload?.isFetComprehensive),
  }
}

function unwrapPayload(payload) {
  if (!payload || typeof payload !== 'object') {
    return emptyPayload()
  }

  if (Object.prototype.hasOwnProperty.call(payload, 'record')) {
    return {
      record: payload.record ?? null,
      additionalReviews: payload.additionalReviews ?? [],
      acknowledgments: payload.acknowledgments ?? [],
      allMembersAcknowledged: Boolean(payload.allMembersAcknowledged),
      isLetterSent: Boolean(payload.isLetterSent),
    }
  }

  return {
    record: payload,
    additionalReviews: [],
    acknowledgments: payload.acknowledgments ?? [],
    allMembersAcknowledged: Boolean(payload.allMembersAcknowledged),
  }
}

function useComprehensiveReview(reviewId, viewer) {
  const query = useQuery({
    queryKey: ['comprehensive-review', reviewId],
    queryFn: () => fetchComprehensiveReview(reviewId),
    enabled: Boolean(reviewId),
  })
  const payload = unwrapPayload(query.data)
  const permissions = permissionFlags(query.data)

  const { refreshAfter, refreshWithResponseAfter } = useReviewQueryWrites({
    keys: [['comprehensive-review', reviewId], ['table-data'], ['fet-teams']],
    responseKey: ['comprehensive-review', reviewId],
  })

  async function saveDraft(formPayload) {
    return refreshAfter(() => saveComprehensiveReview(reviewId, formPayload, viewer))
  }

  async function submit(formPayload) {
    if (formPayload) {
      await saveComprehensiveReview(reviewId, formPayload, viewer)
    }

    return refreshAfter(() => submitComprehensiveReview(reviewId, viewer))
  }

  async function uploadFile(file) {
    return refreshAfter(() => uploadComprehensiveReviewFile(reviewId, file, viewer))
  }

  async function reopen() {
    return refreshAfter(() => reopenComprehensiveReview(reviewId, viewer))
  }

  async function submitFile(file) {
    await uploadComprehensiveReviewFile(reviewId, file, viewer)

    return refreshAfter(() => submitComprehensiveReview(reviewId, viewer))
  }

  async function saveAcknowledgment({ status }) {
    return refreshWithResponseAfter(() => saveFormDAcknowledgment(reviewId, { status }, viewer))
  }

  async function saveAdditionalDraft(formPayload) {
    return refreshAfter(() => saveAdditionalComprehensiveReview(reviewId, formPayload, viewer))
  }

  async function submitAdditional(formPayload) {
    if (formPayload) {
      await saveAdditionalComprehensiveReview(reviewId, formPayload, viewer)
    }

    return refreshAfter(() => submitAdditionalComprehensiveReview(reviewId, viewer))
  }

  async function uploadAdditionalFile(file) {
    return refreshAfter(() => uploadAdditionalComprehensiveReviewFile(reviewId, file, viewer))
  }

  async function submitAdditionalFile(file) {
    await uploadAdditionalComprehensiveReviewFile(reviewId, file, viewer)

    return refreshAfter(() => submitAdditionalComprehensiveReview(reviewId, viewer))
  }

  async function removeAdditional() {
    return refreshAfter(() => deleteAdditionalComprehensiveReview(reviewId, viewer))
  }

  async function removeFile() {
    return refreshAfter(() => deleteComprehensiveReviewFile(reviewId, viewer))
  }

  return {
    record: payload.record,
    additionalReviews: payload.additionalReviews,
    acknowledgments: payload.acknowledgments,
    allMembersAcknowledged: payload.allMembersAcknowledged,
    isLetterSent: Boolean(payload.isLetterSent),
    ...permissions,
    isLoading: Boolean(reviewId) && query.isPending,
    hasError: query.isError,
    saveDraft,
    submit,
    reopen,
    uploadFile,
    submitFile,
    saveAcknowledgment,
    saveAdditionalDraft,
    submitAdditional,
    uploadAdditionalFile,
    submitAdditionalFile,
    removeAdditional,
    removeFile,
  }
}



export default useComprehensiveReview
