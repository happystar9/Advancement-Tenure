import { useCallback, useSyncExternalStore } from 'react'
import { keepPreviousData, useQueries, useQuery, useQueryClient } from '@tanstack/react-query'
import { fetchFetWorkflow } from '../../../api/fet-workflow.js'

// The workflow is worked out from these; when any of them reloads, the workflow reloads too.
const REVIEW_SOURCES = new Set(['review-observations', 'comprehensive-review', 'recommendation-letter'])
const TEAM_SOURCE = 'fet-teams'

function isSourceKey(queryKey, reviewId) {
  const [name, id] = queryKey

  return name === TEAM_SOURCE || (REVIEW_SOURCES.has(name) && String(id) === String(reviewId))
}

function useSourceVersion(reviewId) {
  const queryClient = useQueryClient()
  const cache = queryClient.getQueryCache()
  const subscribe = useCallback((onChange) => cache.subscribe(onChange), [cache])
  const readVersion = useCallback(() => (
    cache.getAll()
      .filter((query) => isSourceKey(query.queryKey, reviewId))
      .reduce((latest, query) => Math.max(latest, query.state.dataUpdatedAt), 0)
  ), [cache, reviewId])

  return useSyncExternalStore(subscribe, readVersion)
}

function workflowQuery(reviewId, facultyId, viewer, version) {
  return {
    queryKey: ['fet-workflow', String(reviewId || ''), String(facultyId || ''), version],
    queryFn: () => fetchFetWorkflow(reviewId, facultyId, viewer),
    enabled: Boolean(reviewId),
    placeholderData: keepPreviousData,
  }
}

// One member's place in the FET steps, from the backend: the signed-in viewer unless facultyId is given.
function useFetWorkflow(reviewId, facultyId, viewer) {
  const version = useSourceVersion(reviewId)
  const query = useQuery(workflowQuery(reviewId, facultyId, viewer, version))

  return {
    workflow: reviewId ? query.data ?? null : null,
    isLoading: Boolean(reviewId) && query.isLoading,
    hasError: Boolean(reviewId) && query.isError,
  }
}

function useFetWorkflows(reviewIds, facultyId, viewer) {
  const results = useQueries({
    queries: reviewIds.map((reviewId) => workflowQuery(reviewId, facultyId, viewer, 0)),
  })

  return results.map((result) => result.data ?? null)
}

export default useFetWorkflow
export { useFetWorkflows }
