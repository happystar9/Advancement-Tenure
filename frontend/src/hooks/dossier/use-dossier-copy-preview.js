import { useQuery } from '@tanstack/react-query'
import { previewDossierCopy } from '../../api/dossiers.js'
import useViewer from '../login/use-viewer.js'

function idsKey(ids) {
  return [...(ids ?? [])].sort((left, right) => left - right).join(',')
}

function hasPicked(payload) {
  return Boolean(payload?.categoryIds?.length || payload?.folderIds?.length || payload?.docIds?.length)
}

function useDossierCopyPreview(facultyId, sourceId, payload) {
  const viewer = useViewer()
  const isEnabled = Boolean(facultyId && sourceId && hasPicked(payload))
  const query = useQuery({
    queryKey: [
      'dossier-copy-preview',
      String(facultyId || ''),
      String(sourceId || ''),
      idsKey(payload?.categoryIds),
      idsKey(payload?.folderIds),
      idsKey(payload?.docIds),
    ],
    queryFn: () => previewDossierCopy(facultyId, { sourceDossierId: sourceId, ...payload }, viewer),
    enabled: isEnabled,
    staleTime: 0,
    gcTime: 0,
  })

  return {
    preview: isEnabled ? query.data ?? null : null,
    isLoading: isEnabled && query.isFetching,
    errorMessage: isEnabled && query.isError ? query.error?.message || 'Could not preview the copy' : '',
  }
}

export default useDossierCopyPreview
