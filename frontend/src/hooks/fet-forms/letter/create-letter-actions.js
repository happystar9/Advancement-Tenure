import {
  deleteLetterDissent,
  deleteRecommendationLetter,
  saveLetterAgreement,
  shareRecommendationLetter,
  uploadLetterDissent,
  uploadRecommendationLetterFile,
} from '../../../api/recommendation-letter.js'
import { requireLetterPdf } from '../../../lib/fet-forms/letter/recommendation-letter.js'

function createLetterActions({ reviewId, viewer, run, runWithResponse }) {
  async function uploadFile(file) {
    requireLetterPdf(file)

    return run(
      () => uploadRecommendationLetterFile(reviewId, file, viewer),
      'Could not upload the letter.',
    )
  }

  async function removeLetter() {
    return run(
      () => deleteRecommendationLetter(reviewId, viewer),
      'Could not delete the letter.',
    )
  }

  async function saveAgreement({ status }) {
    return runWithResponse(
      () => saveLetterAgreement(reviewId, { status }, viewer),
      'Could not save your response.',
    )
  }

  async function sendLetter() {
    return run(
      () => shareRecommendationLetter(reviewId, viewer),
      'Could not send the letter.',
    )
  }

  async function uploadDissent(file) {
    requireLetterPdf(file)

    return run(
      () => uploadLetterDissent(reviewId, file, viewer),
      'Could not upload the letter of dissent.',
    )
  }

  async function removeDissent() {
    return run(
      () => deleteLetterDissent(reviewId, viewer),
      'Could not delete the letter of dissent.',
    )
  }

  return { uploadFile, removeLetter, saveAgreement, sendLetter, uploadDissent, removeDissent }
}

export default createLetterActions
