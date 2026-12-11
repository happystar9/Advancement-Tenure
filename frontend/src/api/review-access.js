import { request } from './request.js'

export function fetchReviewAccess() {
  return request('/api/admin/review-access', { fallback: 'Could not load dossier access' })
}

export function grantReviewAccess(reviewId, memberIds, months) {
  return request(`/api/admin/review-access/${encodeURIComponent(reviewId)}/grant`, {
    method: 'POST',
    json: { memberIds, months },
    fallback: 'Could not grant dossier access',
  })
}

export function revokeReviewAccess(reviewId, memberIds) {
  return request(`/api/admin/review-access/${encodeURIComponent(reviewId)}/revoke`, {
    method: 'POST',
    json: { memberIds },
    fallback: 'Could not revoke dossier access',
  })
}

export function revokeReviewAccessBulk(reviewIds) {
  return request('/api/admin/review-access/revoke', {
    method: 'POST',
    json: { reviewIds },
    fallback: 'Could not revoke dossier access for the selected reviews',
  })
}

export function retryReviewAccess(reviewId) {
  return request(`/api/admin/review-access/${encodeURIComponent(reviewId)}/retry`, {
    method: 'POST',
    fallback: 'Could not retry dossier sharing',
  })
}
