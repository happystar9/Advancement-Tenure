import { request } from './request.js'

function endReviewEarly(reviewId, reason, viewer) {
  return request(`/api/reviews/${reviewId}/end-early`, {
    method: 'POST',
    viewer,
    json: { reason },
    fallback: 'Could not end this review early.',
  })
}

export { endReviewEarly }
