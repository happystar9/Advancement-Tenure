import { request } from './request.js'

export function syncBannerFaculty() {
  return request('/api/admin/banner-sync', {
    method: 'POST',
    fallback: 'Could not pull faculty from Banner',
  })
}
