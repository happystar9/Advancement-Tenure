import TextArea from "./text-area.jsx";
import CriterionEvidence from "./criterion-evidence.jsx";
import { RatingInfoButton } from "./impression-addendum.jsx";

const IMPRESSIONS = [
  "Exceeds Expectations",
  "Meets Expectations",
  "Does Not Meet Expectations",
];

function CriterionCard({
  number,
  title,
  observation = false,
  evidenceLabel,
  evidence,
  comments,
  rating,
  isReadOnly = false,
  isRequired = false,
  isInvalid = false,
  isEvidenceInvalid = false,
  cardId,
  evidenceId,
  evidenceFiles = [],
  onAddEvidence,
  onRemoveEvidence,
  onViewEvidence,
  onChange,
}) {
  const label = evidenceLabel
    ? evidenceLabel
    : observation
      ? "Moments from the class that meet or fail to meet these criteria:"
      : "Evidence that Criterion is Met:";
  const promptClass = isInvalid ? "text-red-700" : "text-badger-600";

  return (
    <section
      id={cardId || undefined}
      className="scroll-mt-32 overflow-hidden rounded-xl border border-badger-200 bg-white"
    >
      <div className="bg-badger-50 px-4 py-3 text-sm font-semibold text-badger-800">
        {number}. {title}
      </div>
      <div className="grid md:grid-cols-[1fr_176px]">
        <div className="divide-y divide-badger-100">
          <TextArea
            label={label}
            value={evidence}
            isReadOnly={isReadOnly}
            isRequired
            isInvalid={isEvidenceInvalid}
            inputId={evidenceId}
            onChange={(value) => onChange({ evidence: value })} />
          <TextArea
            label="Comments (if necessary):"
            value={comments}
            isReadOnly={isReadOnly}
            onChange={(value) => onChange({ comments: value })} />
          {onAddEvidence || evidenceFiles.length > 0 ? (
            <CriterionEvidence
              files={evidenceFiles}
              onAdd={onAddEvidence}
              onRemove={onRemoveEvidence}
              onView={onViewEvidence}
            />
          ) : null}
        </div>
        <div
          className={`flex flex-col justify-center gap-3 border-t border-badger-200 p-4 md:border-t-0 md:border-l ${
            isInvalid ? "bg-red-50 ring-1 ring-inset ring-red-600" : ""
          }`}
        >
          <div className="flex items-center justify-center gap-1.5">
            <p className={`text-center text-xs font-semibold ${promptClass}`}>
              Rating
              {isRequired ? <span className="text-red-700"> *</span> : null}
            </p>
            {!observation ? <RatingInfoButton /> : null}
          </div>
          {IMPRESSIONS.map((impression) => (
            <button
              key={impression}
              type="button"
              disabled={isReadOnly}
              onClick={() => onChange({ rating: impression })}
              className={`cursor-pointer rounded-lg border px-3 py-3 text-xs font-semibold disabled:opacity-70 ${
                rating === impression
                  ? "border-badger-700 bg-badger-700 text-white"
                  : "border-badger-300 bg-white text-badger-700 hover:bg-badger-100"
              }`}
            >
              {impression}
            </button>
          ))}
        </div>
      </div>
    </section>
  );
}

export default CriterionCard
