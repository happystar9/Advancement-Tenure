import { useState } from 'react'
import { hasAllResponses, hasResponseFiles, responsesStatus } from '../../lib/table/packet-pieces.js'
import StepDueDateControl from '../admin/due-dates/step-due-date-control.jsx'
import { readableDate } from '../../lib/admin/due-dates/due-date-text.js'
import PacketOfficeResponses from '../fet-forms/faculty-review/packet-office-responses.jsx'
import { PacketAction } from './packet-row.jsx'

function responsesDueCopy(row) {
  const due = row.fetDeadlines?.responseDue

  return due ? `Due ${readableDate(due)}` : 'No due date set'
}

function PacketResponsesRow({ row, reviewId, viewer, responses, people, onOpenFolder, onViewFile }) {
  const [isOpen, setIsOpen] = useState(false)
  const isAllIn = hasAllResponses(responses)

  return (
    <li className="px-4 py-3">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <button
          type="button"
          onClick={() => setIsOpen((current) => !current)}
          aria-expanded={isOpen}
          className="cursor-pointer text-left text-sm font-medium text-badger-800 hover:underline"
        >
          Responses to Letter of Recommendation
        </button>
        <span className="flex flex-wrap items-center gap-4">
          <span className="text-xs text-gray-500">{responsesStatus(responses)}</span>
          <span className="text-xs text-gray-500">{responsesDueCopy(row)}</span>
          {hasResponseFiles(responses) ? <PacketAction label="Open in SharePoint" onClick={onOpenFolder} /> : null}
          <PacketAction label={isOpen ? 'Hide responses' : 'View responses'} onClick={() => setIsOpen((current) => !current)} />
        </span>
      </div>
      {isOpen ? (
        <div className="mt-4 grid gap-3">
          {isAllIn ? null : (
            <StepDueDateControl row={row} reviewId={reviewId} viewer={viewer} stepId="responses" showDue={false} />
          )}
          <PacketOfficeResponses responses={responses} people={people} onViewFile={onViewFile} />
        </div>
      ) : null}
    </li>
  )
}

export default PacketResponsesRow
