import { request } from './request.js'

const QUERY_KEYS = new Set(['search', 'scope', 'year', 'sort', 'dir', 'allYears'])

function tableSourcePath(source) {
  if (source === 'faculty') {
    return '/api/faculty'
  }

  return '/api/reviews'
}

function buildQuery(filters, extra = {}) {
  const params = new URLSearchParams()

  if (filters.search) {
    params.set('search', filters.search)
  }

  if (filters.scope && filters.scope !== 'all') {
    params.set('scope', filters.scope)
  }

  if (filters.year) {
    params.set('year', filters.year)
  }

  if (filters.sort) {
    params.set('sort', filters.sort)
    params.set('dir', filters.dir || 'asc')
  }

  for (const [key, value] of Object.entries(filters)) {
    if (QUERY_KEYS.has(key) || !value) {
      continue
    }

    params.set(key, value)
  }

  if (filters.allYears || extra.allYears) {
    params.set('allYears', 'true')
  }

  if (extra.type) {
    params.set('type', extra.type)
  }

  if (extra.types) {
    params.set('types', extra.types)
  }

  if (extra.inReviewFlag) {
    params.set('inReviewFlag', 'true')
  }

  if (extra.hasFet) {
    params.set('hasFet', 'true')
  }

  if (extra.isLetterResponse) {
    params.set('isLetterResponse', 'true')
  }

  if (extra.stage) {
    params.set('stage', extra.stage)
  }

  if (extra.needsMou) {
    params.set('needsMou', 'true')
  }

  if (extra.hidesAdjuncts) {
    params.set('hideAdjuncts', 'true')
  }

  if (extra.hidesNonFaculty) {
    params.set('hideNonFaculty', 'true')
  }

  if (extra.needsAnnualEvaluation) {
    params.set('needsAnnualEvaluation', 'true')
  }

  if (extra.currentReview) {
    params.set('currentReview', 'true')
  }

  if (extra.needsForwarding) {
    params.set('needsForwarding', 'true')
  }

  if (extra.needsApproval) {
    params.set('needsApproval', 'true')
  }

  if (extra.pastFet) {
    params.set('pastFet', 'true')
  }

  if (extra.currentFet) {
    params.set('currentFet', 'true')
  }

  if (extra.excludesSelf) {
    params.set('excludeSelf', 'true')
  }

  const query = params.toString()
  return query ? `?${query}` : ''
}

export async function fetchTableData(table, filters, facultyId) {
  const path = tableSourcePath(table.source)
  const extra = { ...table, facultyId }

  return request(`${path}${buildQuery(filters, extra)}`, {
    fallback: 'Failed to load table',
  })
}
