// A&T, the Provost, and the President see packets waiting at their own stage, plus the ones they finished.
// A packet reaches the Provost and President together. It stays in their current packets until the
// whole review is finished, then moves to their completed packets. The server decides that and sends
// it as hasFinalDecision: an interim review ends at the President once any automatic Recommend is final,
// a Board-bound review ends when the Board decides, and a President Don't Recommend ends either one.
// A review an admin ended early leaves every current list; A&T keeps it as completed if the packet reached A&T,
// and the Provost and President keep it as completed if the packet reached them.
function isAtCurrent(row) {
  return Boolean(row.isFetForward && !row.isAtForward && !row.isEndedEarly)
}

function isAtCompleted(row) {
  return Boolean(row.isAtForward || (row.isFetForward && row.isEndedEarly))
}

function isReviewFinished(row) {
  return Boolean(row.hasFinalDecision || row.isEndedEarly)
}

function isWithProvostAndPresident(row) {
  return Boolean(row.isAtForward && !isReviewFinished(row))
}

function isFinishedByProvostAndPresident(row) {
  return Boolean(row.isAtForward && isReviewFinished(row))
}

const PACKET_STAGES = {
  atcCurrent: { isShown: isAtCurrent, needsAction: () => true },
  atcCompleted: { isShown: isAtCompleted, needsAction: () => false },
  provostCurrent: { isShown: isWithProvostAndPresident, needsAction: () => true },
  provostCompleted: { isShown: isFinishedByProvostAndPresident, needsAction: () => false },
  presidentCurrent: { isShown: isWithProvostAndPresident, needsAction: () => true },
  presidentCompleted: { isShown: isFinishedByProvostAndPresident, needsAction: () => false },
}

export { PACKET_STAGES }
