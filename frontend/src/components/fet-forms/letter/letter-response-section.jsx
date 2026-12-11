import { hasDraftOverSubmitted } from '../../../lib/fet-forms/letter/letter-response.js'
import LetterFeedback from './letter-feedback.jsx'
import LetterResponseBoard from './letter-response-board.jsx'
import LetterResponseForm from './letter-response-form.jsx'
import PreviousResponses from './previous-responses.jsx'
import RevisedLetterNotice from './revised-letter-notice.jsx'

function LetterResponseSection({
  letter,
  responses,
  viewer,
  roles,
  variant,
  roleLabel,
  canRespond,
  onViewFile,
  composer = null,
}) {
  const isLoading = letter.isLoading || responses.isLoading
  const hasError = letter.hasError || responses.hasError

  if (hasError) {
    return (
      <p role="status" className="text-sm text-red-700">
        Could not load the letter of recommendation or its responses.
      </p>
    )
  }

  if (isLoading) {
    return <p className="text-sm text-gray-500">Loading...</p>
  }

  return (
    <div className="grid gap-4">
      <RevisedLetterNotice
        revisedAt={responses.revisedAt}
        needsNewResponse={canRespond && !responses.hasSubmitted} />
      <LetterResponseBoard
        letter={letter}
        responses={responses.responses}
        people={responses.people}
        roles={roles}
        onViewFile={onViewFile}
        feedback={(
          <LetterFeedback
            letter={letter}
            viewer={viewer}
            onViewFile={onViewFile}
            isCompact />
        )}
        composer={composer ?? (canRespond ? (
          <div className="grid gap-4">
            {hasDraftOverSubmitted(responses) ? (
              <p role="status" className="text-sm text-gray-600">
                Your submitted response stays on record until you submit this new version.
              </p>
            ) : null}
            <LetterResponseForm
              variant={variant}
              roleLabel={roleLabel}
              canWrite={responses.canWrite}
              packetLockReason={responses.packetLockReason}
              mine={responses.mine}
              isLoading={responses.isLoading}
              actionError={responses.actionError}
              onSaveDraft={responses.saveDraft}
              onAutosave={responses.autosaveDraft}
              onSubmit={responses.submit}
              onUploadFile={responses.uploadFile}
              onRemoveFile={responses.removeFile}
              onViewFile={onViewFile} />
            <PreviousResponses items={responses.previous} onViewFile={onViewFile} />
          </div>
        ) : null)} />
    </div>
  )
}

export default LetterResponseSection
