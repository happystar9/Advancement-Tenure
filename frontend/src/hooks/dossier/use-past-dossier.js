import { useQuery } from '@tanstack/react-query'
import { fetchPastDossier } from '../../api/dossiers.js'

function usePastDossier(facultyId, dossierId) {
  const isEnabled = Boolean(facultyId && dossierId)
  const query = useQuery({
    queryKey: ['past-dossier', String(facultyId || ''), String(dossierId || '')],
    queryFn: () => fetchPastDossier(facultyId, dossierId),
    enabled: isEnabled,
  })

  return {
    dossier: isEnabled ? query.data ?? null : null,
    isLoading: isEnabled && query.isLoading,
    hasError: isEnabled && query.isError && query.data === undefined,
  }
}

export default usePastDossier
