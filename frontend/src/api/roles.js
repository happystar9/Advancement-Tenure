import { request } from './request.js'

export async function fetchRoles() {
  const data = await request('/api/roles', { fallback: 'Failed to load roles' })

  return data.roles ?? []
}
