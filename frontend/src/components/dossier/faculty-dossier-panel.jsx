import { FacultyDrillIn } from '../landing/faculty-overview-back.jsx'
import useAsyncAction from '../../hooks/use-async-action.js'
import useConfirmAction from '../../hooks/use-confirm-action.js'
import useDossier from '../../hooks/dossier/use-dossier.js'
import usePastDossiers from '../../hooks/dossier/use-past-dossiers.js'
import AaStatusNotice from './walk/aa-status-notice.jsx'
import DossierExplorer from './explorer/dossier-explorer.jsx'
import DossierSubmitDialog from './walk/dossier-submit-dialog.jsx'
import ProgressBar from '../progress-bar.jsx'

function FacultyDossierPanel({ facultyId }) {
  const {
    categories,
    progress,
    walk,
    isLoading,
    hasError,
    canAdd,
    submittedAt,
    needsAaReview,
    aaStatus,
    aaReturnNotes,
    hasFet,
    isFetReviewDue,
    addDoc,
    removeDoc,
    removeFolder,
    submit,
    replaceDossier,
    reviews,
    needsCycleChoice,
    hasPastDossier,
    chooseCycle,
  } = useDossier(facultyId)
  const past = usePastDossiers(facultyId)
  const isSubmitted = Boolean(submittedAt)
  const isReady = !isLoading && !hasError
  const submitConfirm = useConfirmAction(submit, 'Could not submit dossier')
  const cycleChoice = useAsyncAction(chooseCycle, 'Could not start this dossier')

  async function chooseDossierStart(choice) {
    await cycleChoice.run(choice)
  }

  return (
    <FacultyDrillIn>
      {isLoading ? (
        <div>
          <p className="text-sm text-gray-500">Loading dossier...</p>
          <ProgressBar isActive label="Loading dossier" className="mt-2 w-full" />
        </div>
      ) : null}
      {hasError ? <p className="text-sm text-red-700">Could not load dossier.</p> : null}
      {isReady ? (
        <AaStatusNotice
          needsAaReview={needsAaReview}
          aaStatus={aaStatus}
          aaReturnNotes={aaReturnNotes}
          editDue={walk?.editDue || ''}
          hasFetTeam={hasFet}
        />
      ) : null}
      {isReady ? (
        <DossierExplorer
          categories={categories}
          isSubmitted={isSubmitted}
          needsAaReview={needsAaReview}
          aaStatus={aaStatus}
          editDue={walk?.editDue || ''}
          isEditOverdue={Boolean(walk?.isEditOverdue)}
          canAdd={canAdd && !needsCycleChoice}
          onAdd={addDoc}
          onDeleteDoc={removeDoc}
          onDeleteFolder={removeFolder}
          onShare={submitConfirm.open}
          onCopied={replaceDossier}
          hasFetTeam={hasFet}
          isFetReviewDue={isFetReviewDue}
          hasPastDossiers={past.hasPastDossiers}
          reviews={reviews}
          needsCycleChoice={needsCycleChoice}
          hasPastDossier={hasPastDossier}
          cycleError={cycleChoice.errorMessage}
          isChoosingCycle={cycleChoice.isPending}
          onChooseCycle={chooseDossierStart}
          coursesFacultyId={facultyId}
        />
      ) : null}

      {submitConfirm.isOpen ? (
        <DossierSubmitDialog
          canSubmit={Boolean(progress?.hasRequiredFiles)}
          isFetReviewDue={isFetReviewDue}
          needsAaReview={needsAaReview}
          editDue={walk?.editDue || ''}
          errorMessage={submitConfirm.errorMessage}
          isSaving={submitConfirm.isPending}
          onClose={submitConfirm.close}
          onConfirm={() => submitConfirm.confirm()}
        />
      ) : null}
    </FacultyDrillIn>
  )
}

export default FacultyDossierPanel
