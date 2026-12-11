import { useRef, useState } from 'react'
import { acceptFromTypes } from '../../lib/upload/file-upload-options.js'
import { selectionFromDataTransfer } from '../../lib/upload/file-drop-items.js'
import DropSurface from './drop-surface.jsx'
import SelectedFiles from './selected-files.jsx'

function selectionLabel(file, folderFiles) {
  if (folderFiles.length > 0) {
    const folderName = folderFiles[0].webkitRelativePath?.split('/')[0] || 'Folder'
    const count = folderFiles.length
    return `${folderName} · ${count} file${count === 1 ? '' : 's'}`
  }

  return file?.name ?? ''
}

function FileDropZone({
  allowedTypes,
  file,
  folderFiles,
  onSelect,
  onClear,
  multiple = false,
  disabled = false,
}) {
  const fileInputRef = useRef(null)
  const [isDragging, setIsDragging] = useState(false)
  const hasSelection = Boolean(file) || folderFiles.length > 0

  async function handleDrop(event) {
    event.preventDefault()
    setIsDragging(false)
    if (disabled) return

    const selection = await selectionFromDataTransfer(event.dataTransfer, multiple)

    if (selection) {
      onSelect(selection)
    }
  }

  function handleDragOver(event) {
    event.preventDefault()
    if (!disabled) setIsDragging(true)
  }

  return (
    <div className="grid gap-2">
      <DropSurface
        title={multiple ? 'Drop one or more files here' : 'Drop a file or folder here'}
        allowedTypes={allowedTypes}
        isDragging={isDragging}
        isDisabled={disabled}
        onActivate={() => fileInputRef.current?.click()}
        onDragEnter={handleDragOver}
        onDragOver={handleDragOver}
        onDragLeave={(event) => {
          if (!event.currentTarget.contains(event.relatedTarget)) {
            setIsDragging(false)
          }
        }}
        onDrop={handleDrop}
      />

      {hasSelection ? (
        <SelectedFiles
          items={[{ key: 'selection', name: selectionLabel(file, folderFiles) }]}
          onRemove={onClear}
          isDisabled={disabled}
        />
      ) : null}

      <input
        ref={fileInputRef}
        type="file"
        multiple={multiple}
        disabled={disabled}
        accept={acceptFromTypes(allowedTypes)}
        className="hidden"
        onChange={(event) => {
          const files = Array.from(event.target.files ?? [])
          if (multiple) {
            if (files.length) onSelect({ kind: 'files', files })
            event.target.value = ''
            return
          }
          const nextFile = files[0]
          if (nextFile) {
            onSelect({ kind: 'file', file: nextFile })
          }
          event.target.value = ''
        }}
      />
    </div>
  )
}

export default FileDropZone
