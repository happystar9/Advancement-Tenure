import DossierExplorer from '../../dossier/explorer/dossier-explorer.jsx'
import { COMPREHENSIVE_PREPARE_NOTICE } from '../../../lib/dossier/comprehensive-prepare.js'
import ObservationPrepareNotice from '../../dossier/walk/observation-prepare-notice.jsx'
import { observationPrepareLabels } from '../../../lib/dossier/observation-prepare.js'
import FetFacultyProfile from './fet-faculty-profile.jsx'
import ProgressBar from '../../progress-bar.jsx'

function DossierTitle({ team, hasProfileInDossier, nameExtra }) {
  if (hasProfileInDossier) {
    return (
      <div className="mb-4">
        <FetFacultyProfile team={team} isSummary nameExtra={nameExtra} />
      </div>
    )
  }

  return <h2 id="faculty-review-dossier-title" className="text-lg font-semibold text-badger-800">Dossier</h2>
}

function FetFacultyReview({
  team,
  dossier,
  showHeld = false,
  highlightObservations = false,
  highlightComprehensive = false,
  hasProfileInDossier = false,
  audience = 'reviewer',
  canEdit = false,
  dossierNote = null,
  nameExtra = null,
}) {
  const hasHeader = !hasProfileInDossier || highlightObservations || highlightComprehensive
  const title = <DossierTitle team={team} hasProfileInDossier={hasProfileInDossier} nameExtra={nameExtra} />

  return (
    <div className="grid gap-6">
      {hasHeader ? (
        <header className="flex flex-wrap items-start justify-between gap-6">
          {hasProfileInDossier ? null : <FetFacultyProfile team={team} isSummary nameExtra={nameExtra} />}
          {highlightObservations ? (
            <div className="min-w-0 max-w-xl">
              <ObservationPrepareNotice />
            </div>
          ) : null}
          {highlightComprehensive ? (
            <div className="min-w-0 max-w-xl">
              <ObservationPrepareNotice message={COMPREHENSIVE_PREPARE_NOTICE} />
            </div>
          ) : null}
        </header>
      ) : null}
      <section
        aria-labelledby={hasProfileInDossier ? undefined : 'faculty-review-dossier-title'}
        aria-label={hasProfileInDossier ? 'Dossier' : undefined}
        className="rounded-2xl border-2 border-badger-300 bg-badger-50 p-4 shadow-sm sm:p-6"
      >
        {dossier.isLoading ? (
          <>
            {title}
            <p role="status" className="mt-4 text-sm text-gray-500">Loading dossier...</p>
            <ProgressBar isActive label="Loading dossier" className="mt-2 w-full" />
          </>
        ) : dossier.hasError ? (
          <>
            {title}
            <p role="alert" className="mt-4 text-sm text-red-700">Could not load this faculty member’s dossier. Please try again.</p>
          </>
        ) : (
          <DossierExplorer
            categories={dossier.categories}
            reviews={dossier.reviews}
            isSubmitted={Boolean(dossier.submittedAt)}
            canAdd={canEdit && dossier.canAdd}
            onAdd={canEdit ? dossier.addDoc : undefined}
            onDeleteDoc={canEdit ? dossier.removeDoc : undefined}
            onDeleteFolder={canEdit ? dossier.removeFolder : undefined}
            includeHeld={showHeld}
            uploadsTitle="Faculty uploads"
            isReadOnly
            showProgress
            heading={hasProfileInDossier ? '' : 'Dossier'}
            headingId="faculty-review-dossier-title"
            header={hasProfileInDossier ? <FetFacultyProfile team={team} isSummary nameExtra={nameExtra} /> : null}
            headerNote={dossierNote}
            audience={audience}
            highlightedLabels={highlightObservations ? observationPrepareLabels(dossier.categories) : []}
          />
        )}
      </section>
    </div>
  )
}

export default FetFacultyReview
