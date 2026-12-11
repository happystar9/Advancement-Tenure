import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import {
  fetchAccess,
  fetchAccessCandidates,
  fetchAccessPlaces,
  grantAccess,
  matchAccessToBanner,
  revokeAccess,
} from '../../api/access.js'

const ACCESS_KEY = ['access']
const BANNER_CONFLICTS_KEY = ['banner-conflicts']

function useAccess(scope) {
  const client = useQueryClient()
  const access = useQuery({
    queryKey: [...ACCESS_KEY, scope],
    queryFn: () => fetchAccess(scope),
    placeholderData: (previous) => previous,
  })

  function refresh() {
    return Promise.all([
      client.invalidateQueries({ queryKey: ACCESS_KEY }),
      client.invalidateQueries({ queryKey: BANNER_CONFLICTS_KEY }),
    ])
  }

  const grant = useMutation({ mutationFn: grantAccess, onSuccess: refresh })
  const revoke = useMutation({ mutationFn: revokeAccess, onSuccess: refresh })
  const matchBanner = useMutation({ mutationFn: matchAccessToBanner, onSuccess: refresh })

  return { access, grant, revoke, matchBanner }
}

export function useAccessCandidates(isEnabled) {
  return useQuery({
    queryKey: [...ACCESS_KEY, 'candidates'],
    queryFn: fetchAccessCandidates,
    enabled: isEnabled,
  })
}

export function useAccessPlaces(isEnabled) {
  return useQuery({
    queryKey: [...ACCESS_KEY, 'places'],
    queryFn: fetchAccessPlaces,
    enabled: isEnabled,
  })
}

export default useAccess
