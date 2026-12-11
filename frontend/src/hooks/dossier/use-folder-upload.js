import { useRef, useState } from 'react'

function payloadFileCount(payload) {
  if (payload?.kind === 'mixed') {
    const folderFileCount = payload.folders.reduce((total, folder) => total + folder.files.length, 0)
    return folderFileCount + payload.files.length
  }

  return payload?.files?.length ?? 1
}

// Accepts a payload or a promise of one, so a dropped folder counts as uploading while it is still being read.
function useFolderUpload(onAdd) {
  const isUploadingRef = useRef(false)
  const [isUploading, setIsUploading] = useState(false)
  const [uploadCount, setUploadCount] = useState(0)
  const [uploadError, setUploadError] = useState('')

  async function upload(payloadSource) {
    if (!onAdd || isUploadingRef.current) {
      return
    }

    isUploadingRef.current = true
    setIsUploading(true)
    setUploadCount(0)
    setUploadError('')

    try {
      const payload = await payloadSource

      if (!payload) {
        setUploadError('No files found to upload.')
        return
      }

      setUploadCount(payloadFileCount(payload))
      await onAdd(payload)
    } catch (error) {
      setUploadError(error?.message || 'Could not upload.')
    } finally {
      isUploadingRef.current = false
      setIsUploading(false)
      setUploadCount(0)
    }
  }

  return {
    isUploading,
    uploadCount,
    uploadError,
    upload: onAdd ? upload : null,
  }
}

export default useFolderUpload
