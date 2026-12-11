import { reviewFilesSharePointUrl } from '../../api/docs.js'
import openInNewTab from '../../lib/open-in-new-tab.js'

// Opens the review's packet folder in SharePoint, where the whole packet can be downloaded.
function useOpenPacket(viewer) {
  return function openPacket(row) {
    openInNewTab(reviewFilesSharePointUrl(row.id, viewer))
  }
}

export default useOpenPacket
