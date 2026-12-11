import { request } from './request.js'

export async function fetchComprehensiveReview(reviewId) {
  return request(`/api/reviews/${reviewId}/comprehensive-review`, {
    fallback: 'Failed to load comprehensive review',
  })
}

export async function saveComprehensiveReview(reviewId, payload, viewer) {
  return request(`/api/reviews/${reviewId}/comprehensive-review`, {
    method: 'PUT',
    viewer,
    json: { payload },
    fallback: 'Failed to save comprehensive review',
  })
}

export async function uploadComprehensiveReviewFile(reviewId, file, viewer) {
  return request(`/api/reviews/${reviewId}/comprehensive-review/file`, {
    method: 'POST',
    viewer,
    file,
    fallback: 'Failed to upload comprehensive review',
  })
}

export async function submitComprehensiveReview(reviewId, viewer) {
  return request(`/api/reviews/${reviewId}/comprehensive-review/submit`, {
    method: 'POST',
    viewer,
    fallback: 'Failed to submit comprehensive review',
  })
}

export async function saveFormDAcknowledgment(reviewId, { status }, viewer) {
  return request(`/api/reviews/${reviewId}/comprehensive-review/acknowledgment`, {
    method: 'POST',
    viewer,
    json: { status },
    fallback: 'Failed to save comprehensive review response',
  })
}

export async function reopenComprehensiveReview(reviewId, viewer) {
  return request(`/api/reviews/${reviewId}/comprehensive-review/reopen`, {
    method: 'POST',
    viewer,
    fallback: 'Failed to reopen comprehensive review',
  })
}

export async function saveAdditionalComprehensiveReview(reviewId, payload, viewer) {
  return request(`/api/reviews/${reviewId}/comprehensive-review/additional`, {
    method: 'PUT',
    viewer,
    json: { payload },
    fallback: 'Failed to save additional comprehensive review',
  })
}

export async function uploadAdditionalComprehensiveReviewFile(reviewId, file, viewer) {
  return request(`/api/reviews/${reviewId}/comprehensive-review/additional/file`, {
    method: 'POST',
    viewer,
    file,
    fallback: 'Failed to upload additional comprehensive review',
  })
}

export async function submitAdditionalComprehensiveReview(reviewId, viewer) {
  return request(`/api/reviews/${reviewId}/comprehensive-review/additional/submit`, {
    method: 'POST',
    viewer,
    fallback: 'Failed to submit additional comprehensive review',
  })
}

export async function deleteComprehensiveReviewFile(reviewId, viewer) {
  return request(`/api/reviews/${reviewId}/comprehensive-review/file`, {
    method: 'DELETE',
    viewer,
    fallback: 'Failed to delete the uploaded comprehensive review',
  })
}

export async function deleteAdditionalComprehensiveReview(reviewId, viewer) {
  return request(`/api/reviews/${reviewId}/comprehensive-review/additional`, {
    method: 'DELETE',
    viewer,
    fallback: 'Failed to delete additional comprehensive review',
  })
}
