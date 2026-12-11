import { dossierSampleUrl, reviewSampleUrl } from '../../api/shared-samples.js'
import openInNewTab from '../../lib/open-in-new-tab.js'

function useSharedSamples() {
  function openSampleUrl(url) {
    openInNewTab(url)
  }

  function openReviewSample(reviewId, sampleId) {
    openSampleUrl(reviewSampleUrl(reviewId, sampleId))
  }

  function openDossierSample(sampleId) {
    openSampleUrl(dossierSampleUrl(sampleId))
  }

  return { openReviewSample, openDossierSample }
}

export default useSharedSamples
