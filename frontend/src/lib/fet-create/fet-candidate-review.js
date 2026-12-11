const NO_REVIEW = '—'

// The server marks a finished or ended review with hasFinalDecision. That review is over,
// so a new team for this person starts a brand-new review instead of reusing it.
function asNewReviewCandidate(person) {
  if (!person?.hasFinalDecision) {
    return person
  }

  return {
    ...person,
    reviewId: null,
    reviewType: NO_REVIEW,
    reviewTypeLabel: NO_REVIEW,
    targetRank: null,
  }
}

export { asNewReviewCandidate }
