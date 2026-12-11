import { request } from './request.js'

export async function fetchRecommendationLetter(reviewId) {
  return request(`/api/reviews/${reviewId}/recommendation-letter`, {
    emptyOn: [404],
    fallback: 'Failed to load letter of recommendation',
  })
}

export async function saveLetterAgreement(reviewId, { status }, viewer) {
  return request(`/api/reviews/${reviewId}/recommendation-letter/agreement`, {
    method: 'POST',
    viewer,
    json: { status },
    fallback: 'Failed to save letter response',
  })
}

export async function shareRecommendationLetter(reviewId, viewer) {
  return request(`/api/reviews/${reviewId}/recommendation-letter/share`, {
    method: 'POST',
    viewer,
    json: {},
    fallback: 'Failed to send the letter of recommendation',
  })
}

export async function fetchPacket(reviewId) {
  return request(`/api/reviews/${reviewId}/packet`, {
    fallback: 'Failed to load the FET packet',
  })
}

export async function submitPacket(reviewId, viewer) {
  return request(`/api/reviews/${reviewId}/packet`, {
    method: 'POST',
    viewer,
    fallback: 'Failed to submit the FET packet',
  })
}

export async function uploadRecommendationLetterFile(reviewId, file, viewer) {
  return request(`/api/reviews/${reviewId}/recommendation-letter/file`, {
    method: 'POST',
    viewer,
    file,
    fallback: 'Failed to upload letter of recommendation',
  })
}

export async function deleteRecommendationLetter(reviewId, viewer) {
  return request(`/api/reviews/${reviewId}/recommendation-letter/file`, {
    method: 'DELETE',
    viewer,
    fallback: 'Failed to delete letter of recommendation',
  })
}

export async function uploadLetterDissent(reviewId, file, viewer) {
  return request(`/api/reviews/${reviewId}/recommendation-letter/dissent`, {
    method: 'POST',
    viewer,
    file,
    fallback: 'Failed to upload letter of dissent',
  })
}

export async function deleteLetterDissent(reviewId, viewer) {
  return request(`/api/reviews/${reviewId}/recommendation-letter/dissent`, {
    method: 'DELETE',
    viewer,
    fallback: 'Failed to delete letter of dissent',
  })
}
