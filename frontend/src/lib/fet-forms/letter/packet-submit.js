const OFFICE_ROLES = ['candidate', 'chair', 'dean']

function hasSubmittedOfficeResponse(responses, role) {
  return (responses ?? []).some((item) => item.authorRole === role && item.isSubmitted)
}

function allOfficeResponsesIn(responses) {
  return OFFICE_ROLES.every((role) => hasSubmittedOfficeResponse(responses, role))
}

// The letter must be shared first, so the candidate, chair and dean each get a response window.
// isDuePassed comes from the server, which counts the due date as passed from the next day, school time.
function responsesAllowPacketSubmit(responses, isDuePassed = false, isLetterShared = false) {
  return Boolean(isLetterShared) && (allOfficeResponsesIn(responses) || Boolean(isDuePassed))
}

export { responsesAllowPacketSubmit }
