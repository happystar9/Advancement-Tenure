import { docDownloadUrl, docSharePointUrl } from '../../api/docs.js'
import { downloadAuthenticatedFile } from '../../api/auth-token.js'
import useViewer from '../login/use-viewer.js'
import openInNewTab from '../../lib/open-in-new-tab.js'

function useDocActions() {
  const viewer = useViewer()

  function openSharePointDoc(docId) {
    openInNewTab(docSharePointUrl(docId, viewer))
  }

  function previewDoc(docId) {
    openSharePointDoc(docId)
  }

  function downloadDoc(docId, filename) {
    downloadAuthenticatedFile(docDownloadUrl(docId, viewer), filename).catch(() => {})
  }

  function openStoredDoc(item) {
    if (!item?.id) {
      return
    }

    openSharePointDoc(item.id)
  }

  return { previewDoc, downloadDoc, openStoredDoc }
}

export default useDocActions
