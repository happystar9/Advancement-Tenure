import { RESPONSE_ROLES } from '../../../lib/fet-forms/letter/office-letter-sections.js'
import { ResponseCards } from '../letter/letter-response-board.jsx'

function PacketOfficeResponses({ responses, people, onViewFile }) {
  return <ResponseCards roles={RESPONSE_ROLES} responses={responses} people={people} onViewFile={onViewFile} />
}

export default PacketOfficeResponses
