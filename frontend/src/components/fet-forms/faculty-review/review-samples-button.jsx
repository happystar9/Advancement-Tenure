import { useState } from 'react'
import FileDialog from '../../docs/file-dialog.jsx'
import { SECONDARY_BUTTON } from '../../button-styles.js'

function ReviewSamplesButton({ title, samples, onOpen, disabled = false, label = 'View samples', className = SECONDARY_BUTTON }) {
  const [isOpen, setIsOpen] = useState(false)

  return (
    <>
      <button
        type="button"
        onClick={() => setIsOpen(true)}
        disabled={disabled}
        className={className}
      >
        {label}
      </button>
      {isOpen ? (
        <FileDialog
          title={title}
          description="Examples to guide your review. Each one opens in SharePoint."
          onClose={() => setIsOpen(false)}
        >
          <ul className="mt-3">
            {samples.map((sample) => (
              <li key={sample.id} className="border-t border-badger-100 first:border-t-0">
                <button
                  type="button"
                  onClick={() => onOpen(sample.id)}
                  className="flex w-full cursor-pointer items-center justify-between gap-3 px-1 py-2 text-left hover:bg-badger-50"
                >
                  <span className="min-w-0 truncate text-sm text-badger-800">{sample.name}</span>
                  <span className="shrink-0 text-xs font-semibold text-badger-700">Open</span>
                </button>
              </li>
            ))}
          </ul>
        </FileDialog>
      ) : null}
    </>
  )
}

export default ReviewSamplesButton
