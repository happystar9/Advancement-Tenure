import { useEffect, useRef, useState } from 'react'

const TRIGGER_CLASS =
  'flex w-full cursor-pointer items-center justify-between rounded-lg border border-badger-200 bg-white px-3.5 py-2.5 text-left text-sm font-normal text-badger-800 outline-none focus:border-orange-500 focus:ring-2 focus:ring-orange-200'

function selectedLabel(folderId, folderOptions, folderName) {
  if (folderName.trim()) {
    return folderName.trim()
  }

  return folderOptions.find((option) => String(option.id) === String(folderId))?.label || 'Section root'
}

function DestinationFolderSelect({
  folderId,
  onFolderChange,
  folderOptions,
  folderName,
  onFolderNameChange,
}) {
  const rootRef = useRef(null)
  const inputRef = useRef(null)
  const [isOpen, setIsOpen] = useState(false)
  const [isNamingFolder, setIsNamingFolder] = useState(Boolean(folderName))

  useEffect(() => {
    function onPointerDown(event) {
      if (!rootRef.current?.contains(event.target)) {
        setIsOpen(false)
      }
    }

    document.addEventListener('pointerdown', onPointerDown)

    return () => {
      document.removeEventListener('pointerdown', onPointerDown)
    }
  }, [])

  useEffect(() => {
    if (isOpen && isNamingFolder) {
      inputRef.current?.focus()
    }
  }, [isOpen, isNamingFolder])

  function pickExisting(nextFolderId) {
    onFolderChange({ target: { value: nextFolderId } })
    onFolderNameChange({ target: { value: '' } })
    setIsNamingFolder(false)
    setIsOpen(false)
  }

  function startNewFolder() {
    onFolderChange({ target: { value: '' } })
    setIsNamingFolder(true)
  }

  return (
    <label className="grid gap-1.5 text-sm font-medium text-badger-700">
      Destination folder
      <div ref={rootRef} className="relative">
        <button type="button" className={TRIGGER_CLASS} onClick={() => setIsOpen((current) => !current)}>
          <span className="truncate">{selectedLabel(folderId, folderOptions, folderName)}</span>
          <svg
            viewBox="0 0 20 20"
            aria-hidden="true"
            className="ml-2 h-4 w-4 shrink-0 text-gray-400"
            fill="currentColor"
          >
            <path d="M5.2 7.5a.75.75 0 0 1 1.06.03L10 11.2l3.74-3.67a.75.75 0 1 1 1.04 1.08l-4.26 4.18a.75.75 0 0 1-1.04 0L5.17 8.61a.75.75 0 0 1 .03-1.11z" />
          </svg>
        </button>

        {isOpen ? (
          <div className="absolute z-10 mt-1 max-h-56 w-full overflow-auto rounded-lg border border-badger-200 bg-white py-1 shadow-lg">
            <button
              type="button"
              onClick={() => pickExisting('')}
              className="block w-full cursor-pointer px-3.5 py-2 text-left text-sm text-badger-800 hover:bg-badger-50"
            >
              Section root
            </button>
            {folderOptions.map((option) => (
              <button
                type="button"
                key={option.id}
                onClick={() => pickExisting(String(option.id))}
                className="block w-full cursor-pointer px-3.5 py-2 text-left text-sm text-badger-800 hover:bg-badger-50"
              >
                {option.label}
              </button>
            ))}
            {isNamingFolder ? (
              <input
                ref={inputRef}
                value={folderName}
                onChange={onFolderNameChange}
                maxLength={64}
                placeholder="New folder name"
                className="mx-2 mb-1 mt-1 w-[calc(100%-1rem)] rounded-md border border-orange-300 px-2.5 py-1.5 text-sm font-normal text-badger-800 outline-none focus:border-orange-500 focus:ring-2 focus:ring-orange-200"
              />
            ) : (
              <button
                type="button"
                onClick={startNewFolder}
                className="block w-full cursor-pointer px-3.5 py-2 text-left text-sm text-gray-500 hover:bg-badger-50"
              >
                New folder
              </button>
            )}
          </div>
        ) : null}
      </div>
    </label>
  )
}

export default DestinationFolderSelect
