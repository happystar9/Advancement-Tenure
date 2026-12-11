import { findLetterResponse, responseHeading } from '../letter/office-letter-sections.js'

function hasSubmittedResponse(responses, authorRole) {
  return Boolean(findLetterResponse(responses, authorRole)?.isSubmitted)
}

// The candidate, dean, and chair responses the packet step waits on, from the responses this viewer can see.
function officeResponseChecks(responses, people) {
  return [
    { id: 'faculty', label: responseHeading('candidate', people?.candidate), isChecked: hasSubmittedResponse(responses, 'candidate') },
    { id: 'dean', label: responseHeading('dean', people?.dean), isChecked: hasSubmittedResponse(responses, 'dean') },
    { id: 'chair', label: responseHeading('chair', people?.chair), isChecked: hasSubmittedResponse(responses, 'chair') },
  ]
}

export default officeResponseChecks
