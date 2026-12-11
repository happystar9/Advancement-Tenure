import {
  FORM_D_PENDING_NOTICE,
  FORM_D_UNREADY,
  rosterAcknowledgmentRows,
} from '../../../lib/fet-forms/shared/acknowledgment.js'
import AcknowledgmentRoster from './acknowledgment-roster.jsx'

function FormDAcknowledgments({
  acknowledgments,
  roster = [],
  allMembersAcknowledged,
  isSubmitted = false,
  viewer,
  onSave,
  isBusy = false,
  isPacketClosed = false,
  heading = '',
}) {
  const rows = acknowledgments?.length
    ? acknowledgments
    : rosterAcknowledgmentRows(roster)

  return (
    <AcknowledgmentRoster
      heading={heading}
      rows={rows}
      viewer={viewer}
      isReady={isSubmitted}
      unreadyLabel={FORM_D_UNREADY}
      pendingNotice={FORM_D_PENDING_NOTICE}
      allMembersAcknowledged={allMembersAcknowledged}
      onSave={onSave}
      isBusy={isBusy}
      isPacketClosed={isPacketClosed}
    />
  )
}

export default FormDAcknowledgments
