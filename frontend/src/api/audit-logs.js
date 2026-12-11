import { request } from './request.js'

export async function logPageView(viewer, { kind, path, label }) {
  await request('/api/audit-logs', {
    method: 'POST',
    viewer,
    json: { kind, path, label },
    fallback: 'Failed to record page view',
  })
}

function auditLogQuery(filters, offset) {
  const params = new URLSearchParams()

  Object.entries({ ...filters, offset }).forEach(function addParam([key, value]) {
    if (value != null && value !== '' && value !== false) {
      params.set(key, String(value))
    }
  })

  const query = params.toString()

  return query ? `?${query}` : ''
}

export function fetchAuditLogs(filters, offset = 0) {
  return request(`/api/admin/audit-logs${auditLogQuery(filters, offset)}`, {
    fallback: 'Could not load audit logs',
  })
}

export function fetchAuditLogSummary() {
  return request('/api/admin/audit-logs/summary', { fallback: 'Could not load audit log summary' })
}
