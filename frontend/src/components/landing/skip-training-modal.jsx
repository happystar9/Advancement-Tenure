import FileDialog from '../docs/file-dialog.jsx'
import { PRIMARY_BUTTON, SECONDARY_BUTTON } from '../button-styles.js'

function SkipTrainingModal({ onGoToTraining, onSkip, onClose }) {
  return (
    <FileDialog title="Skip the review training?" onClose={onClose} panelClassName="max-w-md">
      <p className="mt-3 text-sm leading-6 text-gray-600">
        This is your first visit. The training explains how faculty reviews work. You can complete
        it now or skip it and continue.
      </p>
      <div className="mt-6 flex justify-end gap-3">
        <button type="button" onClick={onGoToTraining} className={PRIMARY_BUTTON}>
          Go to training
        </button>
        <button type="button" onClick={onSkip} className={SECONDARY_BUTTON}>
          Skip tutorial
        </button>
      </div>
    </FileDialog>
  )
}

export default SkipTrainingModal
