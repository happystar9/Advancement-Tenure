import { request } from './request.js'

function sendPacketToPresident(reviewId, viewer) {
  return request(`/api/reviews/${reviewId}/provost-forward`, {
    method: 'PATCH',
    viewer,
    fallback: 'Could not send this packet to the President.',
  })
}

function denyPacketAsProvost(reviewId, viewer) {
  return request(`/api/reviews/${reviewId}/provost-decision`, {
    method: 'PATCH',
    viewer,
    fallback: 'Could not record the Provost position.',
  })
}

function recordPresidentDecision(reviewId, isApproved, viewer) {
  return request(`/api/reviews/${reviewId}/president-decision`, {
    method: 'PATCH',
    viewer,
    json: { approved: isApproved },
    fallback: 'Could not record the President’s recommendation.',
  })
}

function recordPacketRecommendation(roleName, reviewId, isRecommended, viewer) {
  if (roleName === 'president') {
    return recordPresidentDecision(reviewId, isRecommended, viewer)
  }

  return isRecommended ? sendPacketToPresident(reviewId, viewer) : denyPacketAsProvost(reviewId, viewer)
}

export { denyPacketAsProvost, recordPacketRecommendation, recordPresidentDecision, sendPacketToPresident }
