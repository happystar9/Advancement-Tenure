import { request } from './request.js'

export function fetchBannerConflicts(status) {
  const query = status === 'ignored' ? '?status=ignored' : ''

  return request(`/api/admin/banner-conflicts${query}`, {
    fallback: 'Could not load Banner conflicts',
  })
}

export function fetchBannerConflictSummary() {
  return request('/api/admin/banner-conflicts/summary', {
    fallback: 'Could not load the Banner conflict count',
  })
}

export function resolveBannerConflicts(ids, choice, tracks = {}) {
  return request('/api/admin/banner-conflicts/resolve', {
    method: 'POST',
    json: { ids, choice, tracks },
    fallback: 'Could not save the Banner decision',
  })
}

export function fetchMissingRank() {
  return request('/api/admin/banner-conflicts/missing-rank', {
    fallback: 'Could not load faculty missing a rank',
  })
}

export function saveMissingRank(facultyId, rank, rankStartedOn) {
  return request('/api/admin/banner-conflicts/missing-rank', {
    method: 'POST',
    json: { facultyId, rank, rankStartedOn },
    fallback: 'Could not save the rank',
  })
}

export function saveFacultyTrack(facultyId, tenureStatus) {
  return request('/api/admin/banner-conflicts/track', {
    method: 'POST',
    json: { facultyId, tenureStatus },
    fallback: 'Could not save the track',
  })
}
