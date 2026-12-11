import { request } from './request.js'

export function fetchAccess(scope) {
  return request(`/api/admin/access?scope=${encodeURIComponent(scope)}`, {
    fallback: 'Could not load who has access',
  })
}

export function fetchAccessCandidates() {
  return request('/api/admin/access/candidates', {
    fallback: 'Could not load people who can be given access',
  })
}

export function fetchAccessPlaces() {
  return request('/api/admin/access/places', {
    fallback: 'Could not load departments and divisions',
  })
}

export function grantAccess({ role, kind, id, place, firstName, lastName, email }) {
  return request('/api/admin/access/grant', {
    method: 'POST',
    json: { role, kind, id, place, firstName, lastName, email },
    fallback: 'Could not grant access',
  })
}

export function revokeAccess({ role, id }) {
  return request('/api/admin/access/revoke', {
    method: 'POST',
    json: { role, id },
    fallback: 'Could not revoke access',
  })
}

export function matchAccessToBanner({ role, facultyId }) {
  return request('/api/admin/access/match-banner', {
    method: 'POST',
    json: { role, facultyId },
    fallback: 'Could not match Banner',
  })
}
