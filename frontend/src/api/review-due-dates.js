import { request } from './request.js'

function changeStepDueDate(reviewId, step, dueExtendedTo, viewer) {
  return request(`/api/reviews/${reviewId}/due-date`, {
    method: 'PATCH',
    viewer,
    json: { step, dueExtendedTo: dueExtendedTo || null },
    fallback: 'Could not change this due date.',
  })
}

export { changeStepDueDate }
