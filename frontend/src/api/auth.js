import { request } from './request.js'

export function fetchMe(viewer) {
  return request('/api/auth/me', {
    viewer,
    fallback: 'Could not load your account',
  })
}

export async function fetchFacultyPerson(facultyId) {
  const data = await request(`/api/people/faculty/${facultyId}`, {
    fallback: 'Could not load faculty',
  })

  return data.person ?? null
}

export async function fetchAdminPeople() {
  const data = await request('/api/people/admin', {
    fallback: 'Could not load people',
  })

  return data.people ?? []
}

export function markTrainingComplete(facultyId) {
  return request(`/api/faculty/${facultyId}/training-completed`, {
    method: 'PUT',
    fallback: 'Could not update training',
  })
}
