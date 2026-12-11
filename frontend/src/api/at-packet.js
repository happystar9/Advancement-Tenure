import { request } from './request.js'

// The admin records the A&T committee's recommendation and sends the packet on in one call.
function sendPacketToProvost(reviewId, isRecommended, viewer) {
  return request(`/api/reviews/${reviewId}/at-forward`, {
    method: 'PATCH',
    viewer,
    json: { recommend: isRecommended },
    fallback: 'Could not send this packet to the Provost.',
  })
}

export { sendPacketToProvost }
