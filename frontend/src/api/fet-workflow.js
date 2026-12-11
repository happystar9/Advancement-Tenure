import { request } from './request.js'

export async function fetchFetWorkflow(reviewId, facultyId, viewer) {
  const query = facultyId ? `?facultyId=${encodeURIComponent(facultyId)}` : ''

  return request(`/api/reviews/${reviewId}/fet-workflow${query}`, {
    viewer,
    fallback: 'Could not load FET progress',
  })
}
