import { useMutation, useQueryClient } from '@tanstack/react-query'
import { syncBannerFaculty } from '../../api/banner-sync.js'

function useBannerSync() {
  const client = useQueryClient()

  return useMutation({
    mutationFn: syncBannerFaculty,
    onSuccess: () => client.invalidateQueries(),
  })
}

export default useBannerSync
