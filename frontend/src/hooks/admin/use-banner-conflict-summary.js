import { useQuery } from '@tanstack/react-query'
import { fetchBannerConflictSummary } from '../../api/banner-conflicts.js'

function useBannerConflictSummary() {
  return useQuery({
    queryKey: ['banner-conflicts', 'summary'],
    queryFn: fetchBannerConflictSummary,
  })
}

export default useBannerConflictSummary
