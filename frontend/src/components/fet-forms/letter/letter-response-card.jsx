import { formatDateTime } from '../../../lib/format-date.js'
import { responseHeading, waitingOnLabel } from '../../../lib/fet-forms/letter/office-letter-sections.js'
import LetterResponseAttachments from './letter-response-attachments.jsx'
import ResponseStatusBadge from './response-status-badge.jsx'

const FILLED_CLASS = 'rounded-xl border border-badger-200 bg-white px-4 py-3'
const WAITING_CLASS = 'rounded-xl border border-dashed border-badger-300 bg-badger-50 px-4 py-3'

function LetterResponseCard({
  role,
  item,
  title = '',
  personName = '',
  onViewFile,
  showAttachments = true,
  action = null,
}) {
  const heading = title || responseHeading(role, personName)

  if (!item) {
    return (
      <div className={WAITING_CLASS}>
        <CardHeading heading={heading} item={item} />
        <p className="mt-1 text-sm text-gray-500">{waitingOnLabel(role)}</p>
      </div>
    )
  }

  return (
    <div className={FILLED_CLASS}>
      <CardHeading heading={heading} item={item} />
      <p className="mt-1 text-xs text-gray-500">
        {item.authorName}
        {item.authorName && item.updatedAt ? ' · ' : ''}
        {item.updatedAt ? formatDateTime(item.updatedAt) : ''}
      </p>
      {item.content ? (
        <p className="mt-3 whitespace-pre-wrap text-sm leading-relaxed text-gray-800">
          {item.content}
        </p>
      ) : null}
      {showAttachments ? (
        <LetterResponseAttachments files={item.attachments} onViewFile={onViewFile} />
      ) : null}
      {action}
    </div>
  )
}

function CardHeading({ heading, item }) {
  return (
    <div className="flex items-start justify-between gap-2">
      <p className="whitespace-pre-line text-sm font-semibold text-badger-800">{heading}</p>
      <ResponseStatusBadge item={item} />
    </div>
  )
}

export default LetterResponseCard
