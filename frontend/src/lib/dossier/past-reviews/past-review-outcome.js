function pastDossierForReview(review, pastDossiers) {
  return (pastDossiers ?? []).find(function sameReview(item) {
    return String(item.reviewId) === String(review?.id)
  }) ?? null
}

// The backend decides the outcome; this only reads it.
function finalDecision(pastDossier) {
  return pastDossier?.finalDecision ?? null
}

export { finalDecision, pastDossierForReview }
