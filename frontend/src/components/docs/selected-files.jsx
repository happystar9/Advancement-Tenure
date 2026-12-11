import FileIcon from '../icons/file-icon.jsx'
import { REMOVE_LINK } from './upload-styles.js'

// Picked-but-not-yet-saved files, shown as cards under the drop zone. Items are { key, name }.
function SelectedFiles({ items, onRemove, isDisabled = false }) {
  if (items.length === 0) {
    return null
  }

  return (
    <ul aria-label="Selected files" className="grid max-h-60 gap-2 overflow-y-auto">
      {items.map((item) => (
        <li
          key={item.key}
          className="flex items-center gap-3 rounded-xl border border-badger-200 bg-badger-50 px-4 py-3"
        >
          <FileIcon className="h-6 w-6 shrink-0 text-badger-500" />
          <p title={item.name} className="min-w-0 flex-1 truncate text-sm font-medium text-badger-800">
            {item.name}
          </p>
          <button
            type="button"
            disabled={isDisabled}
            aria-label={`Remove ${item.name}`}
            onClick={() => onRemove(item.key)}
            className={REMOVE_LINK}
          >
            Remove
          </button>
        </li>
      ))}
    </ul>
  )
}

export default SelectedFiles
