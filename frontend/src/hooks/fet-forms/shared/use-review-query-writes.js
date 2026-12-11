import { useState } from 'react'
import { useQueryClient } from '@tanstack/react-query'

function isSameKey(left, right) {
  return JSON.stringify(left) === JSON.stringify(right)
}

// `responseKey` is the panel's own query when its write endpoints answer with that
// query's full payload. Writes that use it store that answer directly instead of
// reloading it, then wait for the other `keys` to reload.
function useReviewQueryWrites({ keys, responseKey }) {
  const queryClient = useQueryClient()
  const [actionError, setActionError] = useState('')

  function invalidateKeys(queryKeys) {
    return Promise.all(
      queryKeys.map((queryKey) => queryClient.invalidateQueries({ queryKey })),
    )
  }

  async function invalidate() {
    await invalidateKeys(keys)
  }

  async function refreshAfter(write) {
    const row = await write()

    await invalidate()

    return row
  }

  async function refreshWithResponseAfter(write) {
    const row = await write()

    await queryClient.cancelQueries({ queryKey: responseKey, exact: true })
    queryClient.setQueryData(responseKey, row)
    await invalidateKeys(keys.filter((queryKey) => !isSameKey(queryKey, responseKey)))

    return row
  }

  async function runWith(refresh, write, fallback) {
    setActionError('')

    try {
      return await refresh(write)
    } catch (failure) {
      setActionError(failure.message || fallback)
      throw failure
    }
  }

  function run(write, fallback) {
    return runWith(refreshAfter, write, fallback)
  }

  function runWithResponse(write, fallback) {
    return runWith(refreshWithResponseAfter, write, fallback)
  }

  function clearActionError() {
    setActionError('')
  }

  return {
    invalidate,
    refreshAfter,
    refreshWithResponseAfter,
    run,
    runWithResponse,
    actionError,
    setActionError,
    clearActionError,
  }
}

export default useReviewQueryWrites
