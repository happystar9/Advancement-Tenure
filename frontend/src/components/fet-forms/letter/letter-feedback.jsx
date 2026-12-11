import { useRef, useState } from 'react'
import {
  LETTER_PENDING_NOTICE,
  LETTER_UNREADY,
} from '../../../lib/fet-forms/letter/letter-agreement.js'
import { ownAcknowledgmentStatus } from '../../../lib/fet-forms/shared/acknowledgment.js'
import AcknowledgmentRoster from '../acknowledgments/acknowledgment-roster.jsx'
import LetterDissent from './letter-dissent.jsx'
import { isFetRole } from '../../../lib/login/role-path.js'

function LetterFeedback({ letter, viewer, onViewFile, isCompact = false }) {
  const [isDissentOpen, setIsDissentOpen] = useState(false)
  const canAcknowledge = isFetRole(viewer?.roleName)
  const hasDisagreed = ownAcknowledgmentStatus(letter.agreements, viewer) === 'disagreed'
  const [isSavingAgreement, setIsSavingAgreement] = useState(false)
  const isSavingRef = useRef(false)

  async function saveAgreement(choice) {
    if (isSavingRef.current) {
      return
    }

    isSavingRef.current = true
    setIsSavingAgreement(true)

    try {
      await letter.saveAgreement(choice)
    } catch {
      // The save error is shown through the letter's action error.
    } finally {
      isSavingRef.current = false
      setIsSavingAgreement(false)
    }
  }

  const wrapperClass = isCompact
    ? 'flex flex-wrap items-center gap-3'
    : ''
  const rosterClass = isCompact ? 'min-w-0 flex-1' : 'border-t border-badger-100 px-3 pb-3 pt-1'

  return (
    <div className={wrapperClass}>
      <div className={rosterClass}>
        <AcknowledgmentRoster
          heading="Agree or disagree"
          rows={letter.agreements}
          viewer={viewer}
          isReady={letter.hasLetter}
          unreadyLabel={LETTER_UNREADY}
          pendingNotice={LETTER_PENDING_NOTICE}
          allMembersAcknowledged={letter.allMembersAcknowledged}
          onSave={canAcknowledge ? saveAgreement : undefined}
          isBusy={isSavingAgreement}
          isPacketClosed={letter.isPacketClosed}
          isSent={letter.hasSent}
          isCompact={isCompact}
        />
      </div>
      <LetterDissent
        dissentLetters={letter.dissentLetters}
        isPacketClosed={letter.isPacketClosed}
        isSent={letter.hasSent}
        viewer={viewer}
        hasLetter={letter.hasLetter}
        hasDisagreed={hasDisagreed}
        includeChrome={!isCompact}
        isCompact={isCompact}
        onUpload={letter.uploadDissent}
        onDelete={letter.removeDissent}
        onViewFile={onViewFile}
        isUploadOpen={isDissentOpen}
        onOpenUpload={() => setIsDissentOpen(true)}
        onCloseUpload={() => setIsDissentOpen(false)}
      />
    </div>
  )
}

export default LetterFeedback
