import useOpenReviewFolder from '../../hooks/docs/use-open-review-folder.js'
import { SECONDARY_BUTTON } from '../button-styles.js'

const KIND_TEXT = {
  dossier: {
    label: 'Open dossier folder in SharePoint',
    title: "Opens the candidate's dossier folder in SharePoint in a new tab",
  },
  review: {
    label: 'Open review in SharePoint',
    title: "Opens this review's folder in SharePoint in a new tab",
  },
}

// kind is "dossier" for the candidate's dossier folder or "review" for the review's own files.
function OpenFolderButton({ reviewId, viewer, kind = 'dossier', className = '' }) {
  const { openFolder, canOpen } = useOpenReviewFolder(reviewId, viewer, kind)
  const text = KIND_TEXT[kind] ?? KIND_TEXT.dossier

  if (!canOpen) {
    return null
  }

  return (
    <button
      type="button"
      onClick={openFolder}
      title={text.title}
      className={`${SECONDARY_BUTTON} ${className}`}
    >
      {text.label}
    </button>
  )
}

export default OpenFolderButton
