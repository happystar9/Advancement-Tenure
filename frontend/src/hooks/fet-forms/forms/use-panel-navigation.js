import { useState } from 'react'
import useToast from '../../use-toast.js'

function usePanelNavigation({ isFet, canWrite, record }) {
  const [entryMode, setEntryMode] = useState(isFet && canWrite && !record ? 'new-online' : 'choose')
  const [uploadMode, setUploadMode] = useState(null)
  const [activeAdditional, setActiveAdditional] = useState(null)
  const [actionError, setActionError] = useState('')
  const showToast = useToast()

  function back(notice = '') {
    setUploadMode(null)
    setEntryMode('choose')
    setActiveAdditional(null)
    setActionError('')
    if (typeof notice === 'string' && notice) {
      showToast?.(notice)
    }
    if (typeof window !== 'undefined') {
      window.scrollTo({ top: 0, left: 0, behavior: 'instant' })
    }
  }

  function openMode(mode, additional = null) {
    if (mode === 'upload' || mode === 'additional-upload') {
      setUploadMode(mode)
      setActionError('')
      return
    }
    setUploadMode(null)
    setActiveAdditional(additional)
    setEntryMode(mode === 'online' && isFet && !record ? 'new-online' : mode)
  }

  function closeUpload() {
    setUploadMode(null)
    setActionError('')
  }

  return {
    entryMode,
    setEntryMode,
    uploadMode,
    setUploadMode,
    activeAdditional,
    actionError,
    setActionError,
    back,
    openMode,
    closeUpload,
  }
}

export default usePanelNavigation
