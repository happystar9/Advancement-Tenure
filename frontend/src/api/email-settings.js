import { request } from './request.js'

export function fetchMyEmailPreference() {
  return request('/api/notification-settings', { fallback: 'Could not load your email settings.' })
}

export function saveMyEmailPreference(delivery) {
  return request('/api/notification-settings', {
    method: 'PUT',
    json: { delivery },
    fallback: 'Could not save your email settings.',
  })
}

export function fetchEmailSettings() {
  return request('/api/admin/email-settings', { fallback: 'Could not load the email settings.' })
}

export function saveEmailSettings(settings) {
  return request('/api/admin/email-settings', {
    method: 'PUT',
    json: { settings },
    fallback: 'Could not save the email settings.',
  })
}
