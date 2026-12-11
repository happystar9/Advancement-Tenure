import FileDialog from '../../docs/file-dialog.jsx'
import { PRIMARY_BUTTON, SECONDARY_BUTTON } from '../../button-styles.js'

// No onClose: the person must pick one of the two starts.
function DossierCycleChoice({ errorMessage, isSaving, onChoose }) {
  return (
    <FileDialog title="Start this dossier">
      <p className="mt-2 text-sm text-gray-600">
        A review has finished. Continue from your previous dossier, or start a blank one. Annual reviews and MOUs stay either way.
      </p>
      {errorMessage ? <p className="mt-3 text-sm text-red-700">{errorMessage}</p> : null}
      <div className="mt-4 flex flex-wrap justify-end gap-2">
        <button
          type="button"
          disabled={isSaving}
          onClick={() => onChoose('continue')}
          className={PRIMARY_BUTTON}
        >
          Continue from old dossier
        </button>
        <button
          type="button"
          disabled={isSaving}
          onClick={() => onChoose('blank')}
          className={SECONDARY_BUTTON}
        >
          Create new blank dossier
        </button>
      </div>
    </FileDialog>
  )
}

export default DossierCycleChoice
