import { request } from './request.js'

export async function savePrepareStep(reviewId, { step }, viewer) {
  return request(`/api/reviews/${reviewId}/dossier-reviewed`, {
    method: 'POST',
    viewer,
    json: { step },
    fallback: 'Failed to save this preparation step',
  })
}
