import { useState } from 'react'
import useAtcLetterForm from '../../hooks/atc/use-atc-letter-form.js'
import useReviewSynopsis from '../../hooks/atc/use-review-synopsis.js'
import FileUploadModal from '../docs/file-upload-modal.jsx'
import { DOSSIER_ALLOWED_TYPES } from '../../lib/dossier/explorer/dossier-allowed-types.js'
import LetterUploadButton from '../fet-forms/letter/letter-upload-button.jsx'
import { SECONDARY_BUTTON } from '../button-styles.js'
import { AtcLetter } from './atc-recommendation-summary.jsx'

function YouAvatar() {
  return (
    <span
      className="flex h-8 w-8 shrink-0 items-center justify-center rounded-full bg-orange-400 text-[11px] font-semibold text-badger-900"
      aria-hidden="true">
      You
    </span>
  )
}

function AtcLetterEditor({ synopsis, onViewFile, onHide }) {
  const form = useAtcLetterForm(synopsis)

  async function hide() {
    try {
      await form.flush()
    } catch {
      // The save error is shown above the letter.
      return
    }

    onHide()
  }

  return (
    <div className="grid gap-2">
      <div className="flex flex-wrap items-end justify-between gap-2">
        <div>
          <p className="text-sm font-semibold text-badger-800">A&amp;T Letter</p>
          <p className="mt-0.5 text-xs text-gray-500">
            Write the reasoning from the A&amp;T interview, upload a file, or both. Changes save automatically. Admins
            can read it now. The Provost and the President can read it once an admin sends the packet, and it locks then.
          </p>
        </div>
        <button type="button" onClick={hide} className={SECONDARY_BUTTON}>
          Hide letter
        </button>
      </div>
      {form.errorMessage ? <p role="alert" className="text-sm text-red-700">{form.errorMessage}</p> : null}
      <div className="flex flex-col gap-3 sm:flex-row">
        <div className="flex min-h-56 min-w-0 flex-1 items-start gap-3 rounded-xl border border-badger-200 bg-badger-50 px-3 py-2.5 focus-within:border-orange-500">
          <YouAvatar />
          <textarea
            aria-label="A&T letter"
            className="min-h-52 w-full flex-1 resize-y bg-transparent pt-1.5 text-sm text-badger-800 outline-none"
            placeholder="Summarize the reasoning from the A&T interview..."
            value={form.draft}
            onChange={(event) => form.setDraft(event.target.value)} />
        </div>
        <LetterUploadButton form={form} onViewFile={onViewFile} />
      </div>
      {form.isUploadOpen ? (
        <FileUploadModal
          title="Upload A&T Letter"
          description="Uploading a new file replaces the current one."
          allowedTypes={DOSSIER_ALLOWED_TYPES}
          onClose={form.closeUpload}
          onAdd={form.addFile}
          shouldUploadOnSelect />
      ) : null}
    </div>
  )
}

// The A&T letter is optional, so it stays behind a button until A&T opens it, and can be hidden again.
function AtcLetterSection({ synopsis, onViewFile }) {
  const [isOpen, setIsOpen] = useState(Boolean(synopsis.text || synopsis.file))

  if (isOpen) {
    return <AtcLetterEditor synopsis={synopsis} onViewFile={onViewFile} onHide={() => setIsOpen(false)} />
  }

  return (
    <div className="flex flex-wrap items-center justify-between gap-3">
      <div>
        <p className="text-sm font-semibold text-badger-800">A&amp;T Letter</p>
        <p className="mt-0.5 text-xs text-gray-500">
          Optional. Notes on the reasoning from the A&amp;T interview. Admins can read it now. The Provost and the President
          can read it once the packet is sent.
        </p>
      </div>
      <button type="button" onClick={() => setIsOpen(true)} className={SECONDARY_BUTTON}>
        Add optional letter
      </button>
    </div>
  )
}

// Once an admin sends the packet to the Provost or ends the review early, the letter is read-only.
function LockedLetter({ synopsis, onViewFile, isEndedEarly }) {
  const reason = isEndedEarly ? 'An admin ended this review early' : 'An admin sent this packet to the Provost'

  return (
    <div className="grid gap-3">
      <div>
        <p className="text-sm font-semibold text-badger-800">A&amp;T Letter</p>
        <p className="mt-0.5 text-xs text-gray-500">
          {reason}, so the A&amp;T letter can no longer be changed.
        </p>
      </div>
      <AtcLetter synopsis={synopsis} onViewFile={onViewFile} />
    </div>
  )
}

function AtcLetterResponse({ row, reviewId, viewer, onViewFile }) {
  const synopsis = useReviewSynopsis(reviewId, viewer)

  if (row.isAtForward || row.isEndedEarly) {
    return <LockedLetter synopsis={synopsis} onViewFile={onViewFile} isEndedEarly={!row.isAtForward} />
  }

  if (synopsis.isLoading) {
    return <p className="text-sm text-gray-500">Loading the A&amp;T letter...</p>
  }

  if (synopsis.hasError) {
    return <p role="alert" className="text-sm text-red-700">Could not load the A&amp;T letter.</p>
  }

  return <AtcLetterSection synopsis={synopsis} onViewFile={onViewFile} />
}

export default AtcLetterResponse
