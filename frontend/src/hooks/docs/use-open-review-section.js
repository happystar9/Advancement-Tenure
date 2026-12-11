import { reviewSectionSharePointUrl } from '../../api/docs.js'
import openInNewTab from '../../lib/open-in-new-tab.js'

function useOpenReviewSection(reviewId, viewer) {
  function openSection(section) {
    openInNewTab(reviewSectionSharePointUrl(reviewId, section, viewer))
  }

  return { openSection, canOpen: Boolean(reviewId) }
}

export default useOpenReviewSection
