import { request } from './request.js'
import { viewerQuery } from './viewer-query.js'

export function fetchReviewSynopsis(reviewId, viewer) {
  return request(`/api/reviews/${reviewId}/synopsis`, { viewer, fallback: 'Could not load the A&T letter.' })
}

export function uploadReviewSynopsis(reviewId, file, viewer) {
  return request(`/api/reviews/${reviewId}/synopsis`, { method: 'POST', viewer, file, fallback: 'Could not upload the A&T letter.' })
}

export function deleteReviewSynopsis(reviewId, viewer) {
  return request(`/api/reviews/${reviewId}/synopsis`, { method: 'DELETE', viewer, fallback: 'Could not remove the A&T letter file.' })
}

export function reviewSynopsisFileUrl(reviewId, viewer) {
  return `/api/reviews/${reviewId}/synopsis/file${viewerQuery(viewer)}`
}

export function saveReviewSynopsisText(reviewId, text, viewer) {
  return request(`/api/reviews/${reviewId}/synopsis/text`, { method: 'PUT', viewer, json: { text }, fallback: 'Could not save the A&T letter.' })
}
