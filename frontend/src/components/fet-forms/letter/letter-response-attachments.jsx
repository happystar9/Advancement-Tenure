import { PaperclipIcon } from './letter-icons.jsx'

function LetterResponseAttachments({ files = [], onViewFile }) {
  if (files.length === 0) {
    return null
  }

  return (
    <ul className="mt-3 grid gap-1">
      {files.map((file) => (
        <li key={file.docId}>
          <button
            type="button"
            onClick={() => onViewFile(file.docId)}
            className="inline-flex cursor-pointer items-center gap-1.5 text-xs font-semibold text-badger-700 hover:text-badger-800 hover:underline">
            <PaperclipIcon />
            {file.name}
          </button>
        </li>
      ))}
    </ul>
  )
}

export default LetterResponseAttachments
