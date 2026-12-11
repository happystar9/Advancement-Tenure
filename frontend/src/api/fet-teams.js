import { request } from './request.js'

export async function fetchFetTeams(facultyId, roleName, staffId) {
  return request('/api/fet-teams', {
    viewer: { facultyId, roleName, staffId },
    fallback: 'Failed to load evaluation teams',
  })
}

// Every team the person serves on, whatever office they are acting in.
export async function fetchMyFetTeams(facultyId) {
  return request('/api/fet-teams?scope=mine', {
    viewer: { facultyId },
    fallback: 'Failed to load evaluation teams',
  })
}

// Every team, for the admin's masquerade picker; it works while the admin is acting as someone else.
export async function fetchAllFetTeams() {
  return request('/api/fet-teams?scope=all', { fallback: 'Failed to load evaluation teams' })
}

export async function fetchFacultyPool() {
  const data = await request('/api/faculty?pool=true', { fallback: 'Failed to load faculty' })

  return data.people ?? []
}

export async function createFetTeam(facultyId, roleName, payload, staffId) {
  return request('/api/fet-teams', {
    method: 'POST',
    viewer: { facultyId, roleName, staffId },
    json: payload,
    fallback: 'Failed to create evaluation team',
  })
}

export async function updateFetTeam(facultyId, roleName, reviewId, payload, staffId) {
  return request(`/api/fet-teams/${reviewId}`, {
    method: 'PATCH',
    viewer: { facultyId, roleName, staffId },
    json: payload,
    fallback: 'Failed to update evaluation team',
  })
}

export async function deleteFetTeam(facultyId, roleName, reviewId, staffId) {
  return request(`/api/fet-teams/${reviewId}`, {
    method: 'DELETE',
    viewer: { facultyId, roleName, staffId },
    fallback: 'Failed to delete evaluation team',
  })
}
