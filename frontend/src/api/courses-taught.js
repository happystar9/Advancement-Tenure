import { request } from './request.js'

export async function fetchCoursesTaught(facultyId) {
  const payload = await request(`/api/dossiers/${facultyId}/courses`, {
    fallback: 'Could not load courses taught',
  })

  return payload?.courses ?? []
}
