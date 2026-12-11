import { useState } from 'react'
import useViewer from '../../hooks/login/use-viewer.js'
import useReviewSynopsis from '../../hooks/atc/use-review-synopsis.js'
import AtcSynopsisDialog from './atc-synopsis-dialog.jsx'
import { LINK_BUTTON } from '../button-styles.js'

// Rows open the packet when clicked, so the link and its dialog keep their clicks to themselves.
function stopRowClick(event) {
  event.stopPropagation()
}

// A&T adds or edits its optional letter straight from the packet list.
function AtLetterCell({ row }) {
  const viewer = useViewer()
  const letter = useReviewSynopsis(row.id, viewer)
  const [isDialogOpen, setIsDialogOpen] = useState(false)
  const hasLetter = Boolean(letter.text || letter.file)

  if (letter.isLoading) {
    return <span className="text-xs text-gray-500">Loading...</span>
  }

  if (letter.hasError) {
    return <span className="text-xs text-red-700">Could not load the A&amp;T letter.</span>
  }

  return (
    <span className="flex flex-wrap items-center gap-1" onClick={stopRowClick}>
      <button type="button" onClick={() => setIsDialogOpen(true)} className={LINK_BUTTON}>
        {hasLetter ? 'Edit A&T Letter' : 'Upload A&T Letter'}
      </button>
      {isDialogOpen ? (
        <AtcSynopsisDialog savedText={letter.text} savedFile={letter.file} upload={letter.upload}
          saveText={letter.saveText} onClose={() => setIsDialogOpen(false)} />
      ) : null}
    </span>
  )
}

export default AtLetterCell
