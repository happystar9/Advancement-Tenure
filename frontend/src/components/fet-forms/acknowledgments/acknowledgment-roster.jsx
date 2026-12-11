import {
  acknowledgmentNotice,
  allRowsAcknowledged,
  canAcknowledgeRow,
  endedAccessNotice,
  viewerFacultyId,
  visibleAcknowledgmentRows,
} from '../../../lib/fet-forms/shared/acknowledgment.js'
import AcknowledgmentRow from './acknowledgment-row.jsx'

function AcknowledgmentRoster({
  rows = [],
  viewer,
  isReady,
  unreadyLabel,
  pendingNotice,
  allMembersAcknowledged = false,
  onSave,
  isBusy = false,
  isPacketClosed = false,
  isSent = false,
  heading = '',
  isCompact = false,
}) {
  const viewerId = viewerFacultyId(viewer)
  const visibleRows = visibleAcknowledgmentRows(rows, viewer)
  const notice = acknowledgmentNotice(
    isReady,
    allMembersAcknowledged || allRowsAcknowledged(rows),
    pendingNotice,
  )
  const endedNotice = endedAccessNotice(visibleRows, isReady)

  if (!visibleRows.length) {
    return null
  }

  const items = visibleRows.map((row) => (
    <AcknowledgmentRow
      key={row.facultyId || `${row.name}-${viewerId}`}
      row={row}
      isReady={isReady}
      unreadyLabel={unreadyLabel}
      showAcknowledge={canAcknowledgeRow(
        row,
        viewer,
        isReady,
        onSave,
        isPacketClosed,
        isSent,
      )}
      onSave={onSave}
      isBusy={isBusy}
      isCompact={isCompact}
    />
  ))

  const endedNoticeLine = endedNotice ? (
    <p role="status" className="mt-2 text-xs text-red-700">{endedNotice}</p>
  ) : null

  if (isCompact) {
    return (
      <div>
        <ul aria-label="Agree or disagree" className="flex flex-wrap gap-2">
          {items}
        </ul>
        {endedNoticeLine}
      </div>
    )
  }

  return (
    <div className={heading ? 'mt-3' : ''}>
      {heading ? (
        <h3 className="text-sm font-semibold text-badger-800">{heading}</h3>
      ) : null}
      <ul
        aria-label="Agree or disagree"
        className={`flex flex-wrap gap-x-8 gap-y-3 ${heading ? 'mt-3' : ''}`}
      >
        {items}
      </ul>
      {notice ? (
        <p className={`mt-2 text-xs ${notice.tone}`}>{notice.text}</p>
      ) : null}
      {endedNoticeLine}
    </div>
  )
}

export default AcknowledgmentRoster
