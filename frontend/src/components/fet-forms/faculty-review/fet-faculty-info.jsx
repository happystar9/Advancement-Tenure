import DossierExplorer from "../../dossier/explorer/dossier-explorer.jsx";
import useDossier from "../../../hooks/dossier/use-dossier.js";
import FetFacultyReview from "./fet-faculty-review.jsx";
import ProgressBar from "../../progress-bar.jsx";

function FetFacultyInfo({
  facultyId,
  team,
  showHeld = false,
  layout = "dossier",
  highlightObservations = false,
  highlightComprehensive = false,
  dossierActions = null,
  hasProfileInDossier = false,
  audience = "reviewer",
  canEdit = false,
  dossierNote = null,
  nameExtra = null,
}) {
  const dossier = useDossier(facultyId);
  const { categories, isLoading, hasError, reviews, submittedAt } = dossier;

  if (layout === "page") {
    return (
      <FetFacultyReview
        team={team}
        dossier={dossier}
        showHeld={showHeld}
        highlightObservations={highlightObservations}
        highlightComprehensive={highlightComprehensive}
        hasProfileInDossier={hasProfileInDossier}
        audience={audience}
        canEdit={canEdit}
        dossierNote={dossierNote}
        nameExtra={nameExtra}
      />
    );
  }

  return (
    <section className="grid gap-4 rounded-2xl border-2 border-badger-300 bg-badger-50 p-4 shadow-sm sm:p-6">
      <div className="flex flex-wrap items-start justify-between gap-3">
        <h2 className="text-lg font-semibold text-badger-800">Dossier</h2>
        {dossierActions}
      </div>
      {isLoading ? (
        <div>
          <p className="text-sm text-gray-500">Loading dossier...</p>
          <ProgressBar isActive label="Loading dossier" className="mt-2 w-full" />
        </div>
      ) : null}
      {hasError ? <p className="text-sm text-red-700">Could not load dossier.</p> : null}
      {!isLoading && !hasError ? (
        <DossierExplorer
          categories={categories}
          reviews={reviews}
          isSubmitted={Boolean(submittedAt)}
          canAdd={false}
          includeHeld={showHeld}
          isReadOnly
          showProgress
          uploadsTitle="Faculty uploads"
          audience={audience}
        />
      ) : null}
    </section>
  );
}

export default FetFacultyInfo;
