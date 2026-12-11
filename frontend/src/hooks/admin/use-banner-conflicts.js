import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { fetchBannerConflicts, resolveBannerConflicts } from '../../api/banner-conflicts.js'

const CONFLICTS_KEY = ['banner-conflicts']

function useBannerConflicts(status) {
  const client = useQueryClient()
  const conflicts = useQuery({
    queryKey: [...CONFLICTS_KEY, status],
    queryFn: () => fetchBannerConflicts(status),
  })
  const resolve = useMutation({
    mutationFn: ({ ids, choice, tracks }) => resolveBannerConflicts(ids, choice, tracks),
    onSuccess: () => client.invalidateQueries(),
  })

  return { conflicts, resolve }
}

export default useBannerConflicts
