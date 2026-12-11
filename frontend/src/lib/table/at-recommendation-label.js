function atRecommendationLabel(row) {
  if (!row.hasAtRecommendation) {
    return ''
  }

  return row.isAtRecommended ? 'Recommended' : 'Don’t recommend'
}

// The admin records the A&T recommendation while sending the packet, once the FET packet is complete.
// A review an admin ended early cannot be sent on.
function canForwardToProvost(row) {
  return Boolean(row.isFetForward && row.isLetterComplete && !row.isAtForward && !row.isEndedEarly)
}

export { atRecommendationLabel, canForwardToProvost }
