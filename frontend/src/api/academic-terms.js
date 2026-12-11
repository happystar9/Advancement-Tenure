import { request } from './request.js'

async function fetchAcademicTerms() {
  const data = await request('/api/academic-terms', { fallback: 'Could not load semester dates.' })

  return data?.terms ?? []
}

export { fetchAcademicTerms }
