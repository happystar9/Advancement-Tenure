import ExternalLinkIcon from '../../icons/external-link-icon.jsx'
import { PRIMARY_BUTTON } from '../../button-styles.js'
import InitialsAvatar from '../../initials-avatar.jsx'
import Pill from '../../pill.jsx'

function uploadedLine(letter) {
  if (letter.isRevised) {
    return `Revised ${letter.revisedAt}`
  }

  return letter.uploadedAt ? `Uploaded ${letter.uploadedAt}` : ''
}

function CompactUploaderRow({ letter, onViewFile, details }) {
  return (
    <div className="flex flex-wrap items-center justify-between gap-3">
      <div className="min-w-0 flex-1">{details}</div>
      <button
        type="button"
        onClick={() => onViewFile(letter.record.docId)}
        className="inline-flex cursor-pointer items-center gap-3 rounded-xl bg-badger-700 px-4 py-2 text-left text-white hover:bg-badger-800 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-orange-400"
      >
        <span>
          <span className="block text-sm font-semibold">View FET Letter</span>
          {uploadedLine(letter) ? (
            <span className="block text-[11px] text-badger-100">{uploadedLine(letter)}</span>
          ) : null}
        </span>
        <ExternalLinkIcon />
      </button>
    </div>
  )
}

function LetterUploaderRow({ letter, onViewFile, details = null }) {
  if (!letter.hasLetter) {
    return (
      <p className="text-sm text-gray-500">The letter of recommendation is not on file yet.</p>
    )
  }

  const uploadedBy = letter.record?.uploadedBy || ''

  if (details) {
    return (
      <CompactUploaderRow
        letter={letter}
        onViewFile={onViewFile}
        details={details}
      />
    )
  }

  return (
    <div className="flex flex-wrap items-center justify-between gap-3">
      <div className="flex min-w-0 flex-1 items-start gap-3">
        <InitialsAvatar name={uploadedBy} tone="bg-badger-700 text-white" className="shrink-0" isDecorative />
        <div className="min-w-0 flex-1">
          <p className="text-sm text-badger-800">
            {uploadedBy ? <span className="font-semibold">{uploadedBy}</span> : 'The team'}
            {letter.isRevised ? ' revised the letter' : ' uploaded the letter'}
            {uploadedLine(letter) ? (
              <span className="ml-2 text-xs text-gray-500">{uploadedLine(letter)}</span>
            ) : null}
          </p>
        </div>
      </div>
      <div className="flex items-center gap-2">
        {letter.isRevised ? (
          <Pill tone="orangeStrong">Revised</Pill>
        ) : null}
        <button
          type="button"
          onClick={() => onViewFile(letter.record.docId)}
          className={`${PRIMARY_BUTTON} inline-flex items-center gap-2 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-orange-400`}
        >
          View FET Letter
          <ExternalLinkIcon />
        </button>
      </div>
    </div>
  )
}

export default LetterUploaderRow
