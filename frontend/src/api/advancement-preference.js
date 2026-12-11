import { request } from './request.js'

export function fetchAdvancementPreference(facultyId, viewer) {
  return request(`/api/faculty/${facultyId}/advancement-preference`, {
    viewer,
    fallback: 'Could not load your rank advancement preference.',
  })
}

export function saveAdvancementPreference(facultyId, wantsAdvancement, viewer) {
  return request(`/api/faculty/${facultyId}/advancement-preference`, {
    method: 'PUT',
    viewer,
    json: { wantsAdvancement },
    fallback: 'Could not save your rank advancement preference.',
  })
}
