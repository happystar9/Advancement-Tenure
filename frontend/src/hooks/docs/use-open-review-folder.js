import { reviewFilesSharePointUrl, reviewFolderSharePointUrl } from '../../api/docs.js'
import openInNewTab from '../../lib/open-in-new-tab.js'

const FOLDER_URLS = {
  dossier: reviewFolderSharePointUrl,
  review: reviewFilesSharePointUrl,
}

function useOpenReviewFolder(reviewId, viewer, folder = 'dossier') {
  function openFolder() {
    openInNewTab(FOLDER_URLS[folder](reviewId, viewer))
  }

  return { openFolder, canOpen: Boolean(reviewId) }
}

export default useOpenReviewFolder
