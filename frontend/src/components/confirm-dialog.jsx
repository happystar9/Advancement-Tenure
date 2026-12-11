import FileDialog from './docs/file-dialog.jsx'
import ProgressBar from './progress-bar.jsx'
import Spinner from './spinner.jsx'
import { DANGER_BUTTON, PRIMARY_BUTTON, SECONDARY_BUTTON, SUCCESS_BUTTON } from './button-styles.js'

const CONFIRM_TONES = {
  primary: PRIMARY_BUTTON,
  danger: DANGER_BUTTON,
  success: SUCCESS_BUTTON,
}

function ConfirmNotice({ label, children }) {
  return (
    <p className="mb-4 rounded-lg bg-yellow-50 px-3 py-2 text-sm text-amber-800">
      <span className="font-semibold">{label}: </span>
      {children}
    </p>
  )
}

function ConfirmDialog({
  title,
  description = '',
  message,
  notice = null,
  noticeLabel = 'Note',
  confirmLabel = 'Confirm',
  pendingLabel = 'Saving...',
  cancelLabel = 'Cancel',
  tone = 'primary',
  isPending = false,
  showProgress = false,
  showSpinner = false,
  isConfirmDisabled = false,
  isConfirmHidden = false,
  errorMessage = '',
  onClose,
  onConfirm,
  children,
}) {
  const toneClass = CONFIRM_TONES[tone] ?? PRIMARY_BUTTON
  const confirmClass = showSpinner ? `${toneClass} inline-flex items-center gap-2` : toneClass

  return (
    <FileDialog title={title} description={description} onClose={onClose}>
      <div className="mt-4">
        {notice ? <ConfirmNotice label={noticeLabel}>{notice}</ConfirmNotice> : null}
        {message ? <p className="text-sm text-gray-600">{message}</p> : null}
        {children}
        {errorMessage ? <p role="alert" className="mt-3 text-sm text-red-700">{errorMessage}</p> : null}
        <div className="mt-4 flex justify-end gap-2">
          {isConfirmHidden ? null : (
            <button type="button" onClick={onConfirm} disabled={isPending || isConfirmDisabled} className={confirmClass}>
              {showSpinner ? <Spinner isActive={isPending} /> : null}
              {isPending ? pendingLabel : confirmLabel}
            </button>
          )}
          <button type="button" onClick={onClose} disabled={isPending} className={SECONDARY_BUTTON}>
            {cancelLabel}
          </button>
        </div>
        {showProgress ? <ProgressBar isActive={isPending} label={pendingLabel} className="mt-3" /> : null}
      </div>
    </FileDialog>
  )
}

export default ConfirmDialog
