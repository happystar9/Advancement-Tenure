import { useId, useSyncExternalStore } from 'react'
import { mixedSelectionFromDataTransfer } from '../../lib/upload/file-drop-items.js'
import uploadPayload from '../../lib/upload/dossier-upload-payload.js'
import {
  claimDropEvent,
  clearActiveDropKey,
  getActiveDropKey,
  setActiveDropKey,
  subscribeDropTarget,
} from '../../lib/dossier/explorer/dossier-drop-target.js'

async function droppedPayload(dataTransfer, categoryId, folderId) {
  const selection = await mixedSelectionFromDataTransfer(dataTransfer)

  return selection ? uploadPayload(selection, categoryId, folderId) : null
}

function useDossierFolderDrop({ onDrop, categoryId, folderId }) {
  const dropKey = useId()
  const isDragOver = useSyncExternalStore(subscribeDropTarget, () => getActiveDropKey() === dropKey)

  function handleDragOver(event) {
    if (!onDrop) return
    event.preventDefault()
    if (claimDropEvent(event.nativeEvent)) setActiveDropKey(dropKey)
  }

  function handleDrop(event) {
    if (!onDrop) return
    event.preventDefault()
    event.stopPropagation()
    clearActiveDropKey()
    onDrop(droppedPayload(event.dataTransfer, categoryId, folderId))
  }

  return { isDragOver, handleDragOver, handleDrop }
}

export default useDossierFolderDrop
