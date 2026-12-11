import { request } from './request.js'

export async function fetchReviewObservations(reviewId) {
  return request(`/api/reviews/${reviewId}/observations`, {
    fallback: 'Failed to load observations',
  })
}

export async function createReviewObservation(reviewId, viewer, formType) {
  return request(`/api/reviews/${reviewId}/observations`, {
    method: 'POST',
    viewer,
    json: formType ? { formType } : {},
    fallback: 'Failed to start observation',
  })
}

export async function patchObservation(id, payload, viewer) {
  return request(`/api/observations/${id}`, {
    method: 'PATCH',
    viewer,
    json: { payload },
    fallback: 'Failed to save observation',
  })
}

export async function uploadObservationFile(id, file, viewer, formType) {
  return request(`/api/observations/${id}/file`, {
    method: 'POST',
    viewer,
    file,
    fields: { formType },
    fallback: 'Failed to upload observation',
  })
}

export async function uploadObservationEvidence(id, criterionIndex, file, viewer) {
  return request(`/api/observations/${id}/evidence`, {
    method: 'POST',
    viewer,
    file,
    fields: { criterionIndex: String(criterionIndex) },
    fallback: 'Failed to upload evidence',
  })
}

export async function deleteObservationEvidence(id, evidenceId, viewer) {
  return request(`/api/observations/${id}/evidence/${evidenceId}`, {
    method: 'DELETE',
    viewer,
    fallback: 'Failed to remove evidence',
  })
}

export async function deleteObservation(id, viewer) {
  return request(`/api/observations/${id}`, {
    method: 'DELETE',
    viewer,
    emptyOn: [204, 404],
    fallback: 'Failed to discard observation',
  })
}

export async function submitObservation(id, viewer) {
  return request(`/api/observations/${id}/submit`, {
    method: 'POST',
    viewer,
    fallback: 'Failed to submit observation',
  })
}
