import { scrollToSection } from '../../../lib/fet-forms/forms/online-form-state.js'
import { FORM_CONTENT } from '../../../lib/fet-forms/shared/form-data.js'
import FormNoticeBlock from './form-notice-block.jsx'
import { PRIMARY_BUTTON } from '../../button-styles.js'
import Spinner from '../../spinner.jsx'

function SaveEditsButton({ isBusy, isFinishing, onSave }) {
  return (
    <button type="button" disabled={isBusy} onClick={onSave} className={PRIMARY_BUTTON}>
      {isFinishing ? "Saving..." : "Save Edits"}
    </button>
  );
}

function IncompleteReview({ sections }) {
  if (sections.length === 0) {
    return null;
  }

  return (
    <div role="status" className="mt-4 rounded-lg border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-800">
      <p className="font-semibold">This review is not complete.</p>
      <p className="mt-1">Ratings and evidence are still needed before it can be submitted.</p>
      <ul className="mt-2 list-disc space-y-1 pl-5">
        {sections.map((section) => (
          <li key={section.id}>
            <button
              type="button"
              onClick={() => scrollToSection(section.id)}
              className="cursor-pointer font-semibold underline"
            >
              {section.title}
            </button>
            {`: ${section.missing} of ${section.total} still needed`}
          </li>
        ))}
      </ul>
    </div>
  );
}

function OnlineFormStatus({
  error,
  notice,
  isError,
  saveError,
  isReadOnly,
  canSubmit,
  onSubmit,
  isBusy,
  isFinishing,
  onSaveEdits,
  incompleteSections,
  confirmSubmit,
}) {
  const showSubmit = !isReadOnly && canSubmit && onSubmit;
  const showSaveEdits = Boolean(onSaveEdits);

  return (
    <>
      <FormNoticeBlock error={error} notice={notice} isError={isError} saveError={saveError} />
      {!isReadOnly ? <IncompleteReview sections={incompleteSections} /> : null}
      {!isReadOnly && !showSubmit ? (
        <p className="mt-3 text-sm text-gray-500">
          The FET lead submits the comprehensive review.
        </p>
      ) : null}
      {showSaveEdits || showSubmit ? (
        <div className="mt-5 flex flex-wrap items-center justify-end gap-3">
          {showSubmit ? (
            <button
              type="submit"
              disabled={isBusy}
              className={`inline-flex items-center gap-2 ${PRIMARY_BUTTON}`}
            >
              <Spinner isActive={isBusy} />
              {isBusy ? "Submitting..." : confirmSubmit ? "Submit and Lock Review" : FORM_CONTENT.review.submitLabel}
            </button>
          ) : null}
          {showSaveEdits ? (
            <SaveEditsButton isBusy={isBusy} isFinishing={isFinishing} onSave={onSaveEdits} />
          ) : null}
        </div>
      ) : null}
    </>
  );
}

export default OnlineFormStatus
