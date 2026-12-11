import { COMPACT_SECONDARY_BUTTON } from '../../button-styles.js'

function OnlineFormChrome({ facultyName, undergoing, isBusy, onUpload, hideBack, onBack }) {
  return (
    <>
      <div className="float-right flex flex-wrap items-center justify-end gap-3">
        {onUpload ? (
          <button type="button" disabled={isBusy} onClick={onUpload} className={COMPACT_SECONDARY_BUTTON}>
            Upload PDF
          </button>
        ) : null}
        {!hideBack ? (
          <button type="button" disabled={isBusy} onClick={onBack} className={COMPACT_SECONDARY_BUTTON}>
            Back
          </button>
        ) : null}
      </div>
      <div>
        <h2 className="text-base font-semibold">{facultyName}</h2>
        <p className="text-sm text-gray-500">{undergoing}</p>
      </div>
    </>
  );
}

export default OnlineFormChrome
