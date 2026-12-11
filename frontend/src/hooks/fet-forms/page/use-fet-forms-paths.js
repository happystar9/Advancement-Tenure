import { stripHiddenParams } from '../../../lib/login/role-path.js'
import { COMPREHENSIVE_PREPARE } from '../../../lib/dossier/comprehensive-prepare.js'
import { OBSERVATION_PREPARE } from '../../../lib/dossier/observation-prepare.js'

function pathWithParams(pathname, query) {
  return query ? `${pathname}?${query}` : pathname
}

function prepareQuery(facultyQuery, prepare) {
  const params = new URLSearchParams(facultyQuery)

  params.set('prepare', prepare)

  return params.toString()
}

function useFetFormsPaths(searchParams) {
  const facultyQuery = stripHiddenParams(searchParams, ['view', 'prepare']).toString()
  const observationPrepareQuery = prepareQuery(facultyQuery, OBSERVATION_PREPARE)
  const comprehensivePrepareQuery = prepareQuery(facultyQuery, COMPREHENSIVE_PREPARE)

  return {
    observationPreparePath: `/review-faculty?${observationPrepareQuery}`,
    comprehensivePreparePath: `/review-faculty?${comprehensivePrepareQuery}`,
    observationPath: pathWithParams('/course-observations', facultyQuery),
    observationReviewPath: `/course-observations?${comprehensivePrepareQuery}`,
    comprehensivePath: pathWithParams('/comprehensive-review', facultyQuery),
  }
}

export default useFetFormsPaths
