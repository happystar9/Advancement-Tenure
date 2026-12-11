import { request } from './request.js'

export async function fetchMyLetterReview(viewer) {
  return request('/api/reviews/mine', {
    viewer,
    emptyOn: [404],
    fallback: 'Failed to load your review',
  })
}

export async function fetchLetterResponses(reviewId, viewer) {
  return request(`/api/reviews/${reviewId}/letter-responses`, {
    viewer,
    fallback: 'Failed to load letter responses',
  })
}

export async function saveLetterResponse(reviewId, content, viewer) {
  return request(`/api/reviews/${reviewId}/letter-responses`, {
    method: 'PUT',
    viewer,
    json: { content },
    fallback: 'Failed to save your response',
  })
}

export async function submitLetterResponse(reviewId, content, viewer) {
  return request(`/api/reviews/${reviewId}/letter-responses/submit`, {
    method: 'POST',
    viewer,
    json: { content },
    fallback: 'Failed to submit your response',
  })
}

export async function uploadLetterResponseFile(reviewId, file, viewer) {
  return request(`/api/reviews/${reviewId}/letter-responses/file`, {
    method: 'POST',
    viewer,
    file,
    fallback: 'Failed to attach a file to your response',
  })
}

export async function removeLetterResponseFile(reviewId, docId, viewer) {
  return request(`/api/reviews/${reviewId}/letter-responses/file/${docId}`, {
    method: 'DELETE',
    viewer,
    fallback: 'Failed to remove the attached file',
  })
}
