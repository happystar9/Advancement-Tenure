import { useState } from 'react'
import FileDialog from '../../docs/file-dialog.jsx'
import { reviewLabel } from '../../../lib/dossier/review-label.js'
import ProvostAccessFlag from '../provost-access-flag.jsx'
import { AwaitingAaNote, ShareProblem } from '../review-access-notes.jsx'
import AccessGrantForm from './access-grant-form.jsx'
import AccessRevokeForm from './access-revoke-form.jsx'
import { DANGER_OUTLINE_BUTTON, PRIMARY_BUTTON, SECONDARY_BUTTON } from '../../button-styles.js'
import { ROLE_LABELS, canGrant, hasOpenMember, memberEndLabel, statusLabel } from '../../../lib/admin/review-access/access-labels.js'


function startingMode(review) {
  if (canGrant(review)) {
    return 'grant'
  }

  return hasOpenMember(review) ? 'revoke' : null
}

function MemberList({ review }) {
  return (
    <ul className="grid gap-2">
      {review.members.map((member) => (
        <li key={member.memberId} className="flex flex-wrap items-baseline justify-between gap-2 text-sm">
          <span>
            <span className="font-medium text-gray-800">{member.name}</span>
            <span className="text-gray-500"> - {ROLE_LABELS[member.roleName] || member.roleName}</span>
            {member.email && <span className="block text-xs text-gray-500">{member.email}</span>}
          </span>
          <span className={member.isOpen ? 'text-gray-600' : 'text-orange-800'}>{memberEndLabel(member)}</span>
        </li>
      ))}
    </ul>
  )
}

function ModeButtons({ review, onChoose, onClose }) {
  return (
    <div className="flex flex-wrap gap-3">
      {canGrant(review) && (
        <button type="button" className={PRIMARY_BUTTON} onClick={() => onChoose('grant')}>Grant access</button>
      )}
      {hasOpenMember(review) && (
        <button type="button" className={DANGER_OUTLINE_BUTTON} onClick={() => onChoose('revoke')}>Revoke access</button>
      )}
      <button type="button" className={`ml-auto ${SECONDARY_BUTTON}`} onClick={onClose}>Done</button>
    </div>
  )
}

function ManageAccessDialog({ review, grant, revoke, retry, onClose }) {
  const [mode, setMode] = useState(() => startingMode(review))

  return (
    <FileDialog
      title={`SharePoint access for ${review.candidateName}`}
      description={`${reviewLabel(review.reviewType, review.targetRank)} - ${statusLabel(review)}`}
      onClose={onClose}
      panelClassName="max-w-2xl"
    >
      <div className="-mx-1 mt-3 grid max-h-[70vh] gap-4 overflow-y-auto p-1">
        <ProvostAccessFlag review={review} />
        {review.isAwaitingAa && <AwaitingAaNote aaStatus={review.aaStatus} />}
        {!review.isAwaitingAa && (review.lastError || review.canRetry) && <ShareProblem review={review} retry={retry} />}

        <MemberList review={review} />

        {mode === 'grant' && (
          <AccessGrantForm review={review} grant={grant} onDone={() => setMode(null)} onCancel={() => setMode(null)} />
        )}
        {mode === 'revoke' && (
          <AccessRevokeForm review={review} revoke={revoke} onDone={() => setMode(null)} onCancel={() => setMode(null)} />
        )}
        {!mode && <ModeButtons review={review} onChoose={setMode} onClose={onClose} />}
      </div>
    </FileDialog>
  )
}

export default ManageAccessDialog
