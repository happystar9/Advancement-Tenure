const LANDING_PARAM_KEYS = ['overview']
const OVERVIEW_TIMELINE = 'timeline'

function copyLandingParams(target, searchParams) {
  for (const key of LANDING_PARAM_KEYS) {
    const value = searchParams.get(key)

    if (value) {
      target.set(key, value)
    }
  }
}

function facultyLandingPath(searchParams) {
  const next = new URLSearchParams()

  copyLandingParams(next, searchParams)
  const query = next.toString()

  return query ? `/facultylandingpage?${query}` : '/facultylandingpage'
}

function isTimelineOverview(searchParams) {
  return searchParams.get('overview') === OVERVIEW_TIMELINE
}

export {
  OVERVIEW_TIMELINE,
  copyLandingParams,
  facultyLandingPath,
  isTimelineOverview,
}
