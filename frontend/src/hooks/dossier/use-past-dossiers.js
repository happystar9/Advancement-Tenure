import { useQuery } from '@tanstack/react-query'
import { fetchPastDossiers } from '../../api/dossiers.js'

function usePastDossiers(facultyId) {
  const isEnabled = Boolean(facultyId)
  const query = useQuery({
    queryKey: ['past-dossiers', String(facultyId || '')],
    queryFn: () => fetchPastDossiers(facultyId),
    enabled: isEnabled,
  })
  const pastDossiers = isEnabled ? query.data?.pastDossiers ?? [] : []

  return {
    pastDossiers,
    hasPastDossiers: pastDossiers.length > 0,
    isLoading: isEnabled && query.isLoading,
    hasError: isEnabled && query.isError && query.data === undefined,
  }
}

export default usePastDossiers
