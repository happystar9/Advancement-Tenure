import { allowedTypesLabel } from '../../lib/upload/file-upload-options.js'
import { dropZoneClass } from './upload-styles.js'

function DropIcon() {
  return (
    <svg
      viewBox="0 0 24 24"
      aria-hidden="true"
      className="h-8 w-8 text-badger-400"
      fill="none"
      stroke="currentColor"
      strokeWidth="1.5"
    >
      <path
        strokeLinecap="round"
        strokeLinejoin="round"
        d="M12 16.5V4.5m0 12 3.5-3.5M12 16.5 8.5 13M5 16.5v2A1.5 1.5 0 0 0 6.5 20h11a1.5 1.5 0 0 0 1.5-1.5v-2"
      />
    </svg>
  )
}

// The dashed drop target shared by every upload dialog. Drag handlers are passed through.
function DropSurface({
  title,
  hint = 'or click to browse files',
  allowedTypes = [],
  isDragging = false,
  isDisabled = false,
  onActivate,
  ...dragHandlers
}) {
  const allowedLabel = allowedTypesLabel(allowedTypes)

  function activate() {
    if (!isDisabled) {
      onActivate()
    }
  }

  return (
    <div
      role="button"
      tabIndex={isDisabled ? -1 : 0}
      aria-disabled={isDisabled}
      onClick={activate}
      onKeyDown={(event) => {
        if (event.key === 'Enter' || event.key === ' ') {
          event.preventDefault()
          activate()
        }
      }}
      {...dragHandlers}
      className={`flex min-h-36 flex-col items-center justify-center rounded-2xl border-2 border-dashed px-4 py-6 text-center transition ${
        isDisabled ? 'cursor-not-allowed' : 'cursor-pointer'
      } ${dropZoneClass({ isDragging, isDisabled })}`}
    >
      <DropIcon />
      <p className="mt-3 text-sm font-medium text-badger-800">{title}</p>
      <p className="mt-1 text-xs text-gray-500">{hint}</p>
      {allowedLabel ? <p className="mt-2 text-xs text-gray-500">{allowedLabel}</p> : null}
    </div>
  )
}

export default DropSurface
