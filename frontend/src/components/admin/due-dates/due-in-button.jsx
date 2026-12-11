import { readableDate } from '../../../lib/admin/due-dates/due-date-text.js'
import { SECONDARY_BUTTON } from '../../button-styles.js'

function currentDueCopy(due, isExtended) {
  if (!due) {
    return 'No due date set'
  }

  return `Currently due on ${readableDate(due)}${isExtended ? ' (extended)' : ''}`
}

function DueInButton({ title, due, isExtended, isDisabled, onClick }) {
  return (
    <button type="button" disabled={isDisabled} onClick={onClick} className={`${SECONDARY_BUTTON} w-full text-left`}>
      <span className="block">Change {title} due date</span>
      <span className="mt-0.5 block text-xs font-normal text-gray-600">{currentDueCopy(due, isExtended)}</span>
    </button>
  )
}

export default DueInButton
