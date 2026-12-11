import { request } from './request.js'

export async function fetchPeopleByRole(roleName) {
  const data = await request(`/api/people?role=${encodeURIComponent(roleName)}`, {
    fallback: 'Failed to load people',
  })

  return data.people ?? []
}
