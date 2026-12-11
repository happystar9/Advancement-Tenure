export {
  decidedAcknowledgmentRows,
  ownAcknowledgmentStatus,
  rosterAcknowledgmentRows,
  viewerFacultyId,
} from '../shared/acknowledgment.js'

function comprehensiveProcessLine({ isSubmitted, allMembersAcknowledged }) {
  if (isSubmitted && allMembersAcknowledged) {
    return 'All FET members have agreed or disagreed with this review.'
  }

  if (isSubmitted) {
    return 'Submitted by the FET lead. Agree or disagree with the group review in the card below.'
  }

  return 'The FET lead submits this shared Form D. After it is submitted, every FET member must agree or disagree.'
}

export { comprehensiveProcessLine }
