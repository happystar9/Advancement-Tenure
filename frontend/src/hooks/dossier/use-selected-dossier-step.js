import { useState } from 'react'

function nextDossierStep(walk) {
  if (walk?.respond === 'done') {
    return 'final-review'
  }

  return 'respond-fet-lor'
}

function useSelectedDossierStep(facultyId, walk, isReady) {
  const [selectedTileId, setSelectedTileId] = useState('edit-dossier')
  const [placedKey, setPlacedKey] = useState(null)
  const readyKey = isReady ? String(facultyId ?? '') : null
  const editIsClosed = walk?.edit === 'done'

  if (readyKey && placedKey !== readyKey) {
    setPlacedKey(readyKey)
    setSelectedTileId(editIsClosed ? nextDossierStep(walk) : 'edit-dossier')
  }

  return [selectedTileId, setSelectedTileId]
}

export default useSelectedDossierStep
