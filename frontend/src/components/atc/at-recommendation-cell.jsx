import { useState } from 'react'
import useDocActions from '../../hooks/docs/use-doc-actions.js'
import useViewer from '../../hooks/login/use-viewer.js'
import useReviewSynopsis from '../../hooks/atc/use-review-synopsis.js'
import FileDialog from '../docs/file-dialog.jsx'
import { atRecommendationLabel } from '../../lib/table/at-recommendation-label.js'
import { AtcLetter } from './atc-recommendation-summary.jsx'
import { LINK_BUTTON } from '../button-styles.js'

// Rows and cards open the packet when clicked, so the link and its dialog keep their clicks to themselves.
function stopRowClick(event) {
  event.stopPropagation()
}

function AtLetterDialog({ row, onClose }) {
  const viewer = useViewer()
  const { previewDoc } = useDocActions()
  const synopsis = useReviewSynopsis(row.id, viewer)
  const recorded = atRecommendationLabel(row)

  return (
    <FileDialog title="A&T Letter" description={row.name} onClose={onClose}>
      <div className="mt-4 grid gap-4">
        <p className="text-sm font-semibold text-badger-800">
          {recorded ? `A&T recommendation: ${recorded}` : 'A&T has not recorded a recommendation yet.'}
        </p>
        <AtcLetter synopsis={synopsis} onViewFile={previewDoc} />
      </div>
    </FileDialog>
  )
}

function AtRecommendationCell({ row }) {
  const [isDialogOpen, setIsDialogOpen] = useState(false)

  return (
    <span className="flex flex-col items-start gap-0.5" onClick={stopRowClick}>
      <span>{atRecommendationLabel(row) || '—'}</span>
      {row.hasAtLetter ? (
        <button type="button" onClick={() => setIsDialogOpen(true)} className={LINK_BUTTON}>
          View A&amp;T Letter
        </button>
      ) : (
        <span className="text-xs text-gray-500">No letter</span>
      )}
      {isDialogOpen ? <AtLetterDialog row={row} onClose={() => setIsDialogOpen(false)} /> : null}
    </span>
  )
}

export default AtRecommendationCell
