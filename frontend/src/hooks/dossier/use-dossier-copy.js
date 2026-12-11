import { useState } from 'react'
import { copyFromPastDossier } from '../../api/dossiers.js'
import useAsyncAction from '../use-async-action.js'
import useViewer from '../login/use-viewer.js'
import useDossier from './use-dossier.js'
import usePastDossier from './use-past-dossier.js'
import usePastDossiers from './use-past-dossiers.js'

function useDossierCopy(facultyId, initialDossierId) {
  const viewer = useViewer()
  const current = useDossier(facultyId)
  const pastList = usePastDossiers(facultyId)
  const [chosenId, setChosenId] = useState(initialDossierId ? Number(initialDossierId) : null)
  const sourceId = resolveSourceId(pastList.pastDossiers, chosenId, initialDossierId)
  const source = usePastDossier(facultyId, sourceId)
  const copyAction = useAsyncAction(copyIntoCurrent, 'Could not copy into the current dossier')

  function chooseSource(nextId) {
    copyAction.clearError()
    setChosenId(Number(nextId))
  }

  function copyIntoCurrent(payload) {
    return copyFromPastDossier(facultyId, {
      sourceDossierId: sourceId,
      categoryIds: payload.categoryIds,
      folderIds: payload.folderIds,
      docIds: payload.docIds,
    }, viewer)
  }

  async function copyItems(payload) {
    const outcome = await copyAction.run(payload)

    return outcome.isOk ? outcome.result : null
  }

  return {
    pastDossiers: pastList.pastDossiers,
    sourceId,
    chooseSource,
    sourceDossier: source.dossier,
    canCopy: current.canAdd && !current.hasError,
    isCurrentLoading: current.isLoading,
    isListLoading: pastList.isLoading,
    hasListError: pastList.hasError,
    hasSourceError: source.hasError,
    hasCurrentError: current.hasError,
    isSaving: copyAction.isPending,
    errorMessage: copyAction.errorMessage,
    copyItems,
  }
}

function resolveSourceId(pastDossiers, chosenId, initialDossierId) {
  if (pastDossiers.some(function same(item) {
    return item.dossierId === chosenId
  })) {
    return chosenId
  }

  const initial = Number(initialDossierId)
  const match = pastDossiers.find(function same(item) {
    return item.dossierId === initial
  })

  if (match) {
    return match.dossierId
  }

  return pastDossiers[0]?.dossierId ?? null
}

export default useDossierCopy
